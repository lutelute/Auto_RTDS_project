# RTDS 系統解析自動化システム 仕様書

**作成日**: 2024年12月
**バージョン**: 1.0
**目的**: RTDSによる複数ケース系統解析の完全自動化

-----

## 1. システム概要

### 1.1 目的

- インバータ接続箇所を変更した数十ケースの系統解析を自動実行
- Draft編集 → 潮流計算 → Runtime実行 → データ収集の一連のプロセスを無人化

### 1.2 処理フロー

```
[ケース定義] → [Draft編集] → [潮流計算] → [コンパイル] → [Runtime実行] → [データ保存]
     ↓             ↓            ↓            ↓              ↓              ↓
  JSON/CSV    .dfx修正    擬似負荷配置   .so/.dll生成   事故シミュレーション  .csv/.mat
```

-----

## 2. システム要件

### 2.1 ハードウェア/ソフトウェア

- RTDS実機またはシミュレータ
- RSCAD (Draft/Runtime環境)
- Python 3.8+
- 外部制御用API: RSCAD Runtime API または ファイルベース制御

### 2.2 必要なライブラリ (Python)

```python
- lxml または xml.etree.ElementTree  # Draft XML編集
- pandas                              # ケース管理・データ処理
- subprocess                          # RSCAD CLI実行
- rscad_api (要確認)                  # Runtime制御 (ベンダー提供)
- numpy, matplotlib                   # データ解析・可視化
```

-----

## 3. 処理ステップ詳細

### 3.1 ケース定義 (入力)

**ケース設定ファイル例**: `cases.json`

```json
{
  "base_draft": "base_system.dfx",
  "cases": [
    {
      "case_id": 1,
      "inverter_bus": "BUS_103",
      "inverter_P": 50.0,
      "inverter_Q": 10.0,
      "fault_location": "LINE_12_34",
      "fault_time": 5.0,
      "simulation_time": 100.0
    },
    {
      "case_id": 2,
      "inverter_bus": "BUS_205",
      "inverter_P": 75.0,
      "inverter_Q": 15.0,
      "fault_location": "LINE_23_45",
      "fault_time": 5.0,
      "simulation_time": 100.0
    }
  ]
}
```

-----

### 3.2 Draft編集

**目的**: インバータ接続箇所と擬似負荷を自動配置

#### 3.2.1 Draftファイル構造 (.dfx)

- XML形式 (要調査: RTDSバージョンによる差異)
- 主要セクション:
  - `<Components>`: 機器リスト
  - `<Connections>`: 接続情報
  - `<Parameters>`: パラメータ設定

#### 3.2.2 編集内容

1. **インバータコンポーネントの移動**
   - 接続先バスノードIDを変更
   - 座標位置を調整 (オプション)
2. **擬似負荷の配置**
   - 対応するバスに負荷コンポーネント追加
   - 負荷値: `-P_inverter`, `-Q_inverter` (マイナス負荷)
   - スイッチコンポーネント追加 (Runtime制御用)

#### 3.2.3 実装方針

```python
def modify_draft(base_draft, case_config, output_path):
    """
    Draftファイルを編集

    Args:
        base_draft: ベースDraftファイルパス
        case_config: ケース設定 (dict)
        output_path: 出力Draftファイルパス
    """
    tree = ET.parse(base_draft)
    root = tree.getroot()

    # 1. インバータ接続先変更
    inverter_component = root.find(f".//Component[@name='INVERTER_1']")
    inverter_component.set('bus', case_config['inverter_bus'])

    # 2. 擬似負荷追加
    pseudo_load = create_pseudo_load_component(
        bus=case_config['inverter_bus'],
        P=-case_config['inverter_P'],
        Q=-case_config['inverter_Q']
    )
    root.find('.//Components').append(pseudo_load)

    # 3. スイッチ追加
    switch = create_switch_component(
        name=f"SW_PSEUDO_LOAD_{case_config['case_id']}",
        connected_to=pseudo_load
    )
    root.find('.//Components').append(switch)

    tree.write(output_path)
```

-----

### 3.3 初期潮流計算

#### 3.3.1 実行方法

**方法A: RSCAD CLIコマンド**

```bash
rscad -batch -loadflow modified_case_01.dfx
```

**方法B: Runtime APIでPWLFコンポーネント実行**

```python
rt = RSCADRuntime()
rt.load_draft("modified_case_01.dfx")
rt.execute_component("PowerWorldLoadFlow")
rt.wait_convergence(timeout=60)
```

#### 3.3.2 出力

- 潮流計算結果が Draft に反映される
- 収束判定を確認 (要実装)

-----

### 3.4 コンパイル

#### 3.4.1 実行方法

```bash
rscad -compile modified_case_01.dfx -output case_01.so
```

または Runtime API:

```python
rt.compile_draft("modified_case_01.dfx", output="case_01")
```

#### 3.4.2 出力

- コンパイル済みモデル: `.so` (Linux) / `.dll` (Windows)
- ログファイル: コンパイルエラーチェック用

-----

### 3.5 Runtime実行

#### 3.5.1 制御シーケンス

```
時刻 0s:    Runtime起動、モデルロード
時刻 0-5s:  初期状態で安定化
時刻 5s:    (1) 擬似負荷スイッチ開放
            (2) 記録ロック解除
            (3) 記録開始
時刻 10s:   (4) 事故発生
時刻 110s:  (5) 記録停止
            (6) データ保存
```

#### 3.5.2 Runtime制御API仕様 (想定)

```python
class RTDSRuntimeController:
    def __init__(self, model_path):
        """Runtimeモデルをロード"""
        pass

    def start_simulation(self):
        """シミュレーション開始"""
        pass

    def set_control(self, control_name, value):
        """
        制御信号設定

        Args:
            control_name: 制御対象名 (例: "SW_PSEUDO_LOAD_1")
            value: 0 (開) / 1 (閉)
        """
        pass

    def unlock_plot(self):
        """記録ロック解除"""
        pass

    def start_recording(self):
        """データ記録開始"""
        pass

    def trigger_fault(self, fault_name):
        """事故トリガー"""
        pass

    def stop_recording(self):
        """データ記録停止"""
        pass

    def save_data(self, output_path):
        """記録データ保存"""
        pass

    def wait(self, seconds):
        """指定秒数待機"""
        pass

    def shutdown(self):
        """Runtime終了"""
        pass
```

#### 3.5.3 実装例

```python
def execute_runtime_sequence(model_path, case_config, output_dir):
    """
    Runtime自動実行

    Args:
        model_path: コンパイル済みモデルパス
        case_config: ケース設定
        output_dir: 出力ディレクトリ
    """
    rt = RTDSRuntimeController(model_path)

    try:
        # 起動・初期化
        rt.start_simulation()
        rt.wait(5)  # 安定化

        # (1) 擬似負荷遮断
        switch_name = f"SW_PSEUDO_LOAD_{case_config['case_id']}"
        rt.set_control(switch_name, 0)  # 開放

        # (2) 記録準備
        rt.unlock_plot()
        rt.start_recording()

        # (3) 事故発生までの待機
        rt.wait(case_config['fault_time'])

        # (4) 事故発生
        rt.trigger_fault(case_config['fault_location'])

        # (5) 記録時間
        rt.wait(case_config['simulation_time'])

        # (6) 記録停止・保存
        rt.stop_recording()
        output_file = f"{output_dir}/case_{case_config['case_id']}_result.csv"
        rt.save_data(output_file)

    finally:
        rt.shutdown()

    return output_file
```

-----

### 3.6 データ保存・後処理

#### 3.6.1 出力データ形式

- CSV: 時系列データ (電圧, 電流, 周波数, etc.)
- MAT: MATLAB互換形式 (オプション)

#### 3.6.2 データ構造例

```csv
Time,Bus_103_Voltage,Bus_103_Frequency,Inverter_P,Inverter_Q,Fault_Status
0.0,1.0,60.0,50.0,10.0,0
0.01,1.0,60.0,50.0,10.0,0
...
10.0,0.85,59.8,48.5,9.2,1
...
```

-----

## 4. 全体フロー実装

### 4.1 メインスクリプト構造

```python
import json
from pathlib import Path

class RTDSAutomationSystem:
    def __init__(self, config_path, output_dir):
        self.config = self.load_config(config_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def load_config(self, config_path):
        with open(config_path) as f:
            return json.load(f)

    def run_all_cases(self):
        """全ケース自動実行"""
        results = []

        for case in self.config['cases']:
            print(f"Processing Case {case['case_id']}...")

            # Step 1: Draft編集
            draft_path = self.modify_draft(case)

            # Step 2: 潮流計算
            self.run_load_flow(draft_path)

            # Step 3: コンパイル
            model_path = self.compile_model(draft_path)

            # Step 4: Runtime実行
            result_file = self.execute_runtime(model_path, case)

            results.append({
                'case_id': case['case_id'],
                'result_file': result_file,
                'status': 'completed'
            })

            print(f"Case {case['case_id']} completed: {result_file}")

        # 結果サマリー保存
        self.save_summary(results)
        return results

    def modify_draft(self, case):
        """Draft編集 (3.2参照)"""
        # TODO: 実装
        pass

    def run_load_flow(self, draft_path):
        """潮流計算 (3.3参照)"""
        # TODO: 実装
        pass

    def compile_model(self, draft_path):
        """コンパイル (3.4参照)"""
        # TODO: 実装
        pass

    def execute_runtime(self, model_path, case):
        """Runtime実行 (3.5参照)"""
        # TODO: 実装
        pass

    def save_summary(self, results):
        """結果サマリー保存"""
        summary_path = self.output_dir / "summary.json"
        with open(summary_path, 'w') as f:
            json.dump(results, f, indent=2)

# 実行
if __name__ == "__main__":
    automation = RTDSAutomationSystem(
        config_path="cases.json",
        output_dir="./results"
    )
    automation.run_all_cases()
```

-----

## 5. エラーハンドリング

### 5.1 想定エラー

1. **Draft編集エラー**: XML構造の不整合
2. **潮流計算不収束**: パラメータ設定ミス
3. **コンパイルエラー**: モデル構成エラー
4. **Runtime通信エラー**: API接続失敗
5. **タイムアウト**: シミュレーション応答なし

### 5.2 対策

```python
def execute_with_retry(func, max_retries=3, *args, **kwargs):
    """リトライ機構付き実行"""
    for attempt in range(max_retries):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            print(f"Retry {attempt+1}/{max_retries}: {e}")
            time.sleep(5)
```

-----

## 6. ファイル構成

```
rtds_automation/
├── config/
│   └── cases.json              # ケース定義
├── drafts/
│   ├── base_system.dfx         # ベースDraft
│   └── modified/               # 編集済みDraft
│       ├── case_01.dfx
│       └── case_02.dfx
├── compiled/                   # コンパイル済みモデル
│   ├── case_01.so
│   └── case_02.so
├── results/                    # 解析結果
│   ├── case_01_result.csv
│   ├── case_02_result.csv
│   └── summary.json
├── src/
│   ├── draft_editor.py         # Draft編集
│   ├── runtime_controller.py   # Runtime制御
│   └── main.py                 # メインスクリプト
└── README.md
```

-----

## 7. 実装タスクリスト

### Phase 1: 調査・準備

- [ ] RSCAD Runtime API仕様確認 (ベンダードキュメント)
- [ ] Draft XMLフォーマット解析 (実ファイル確認)
- [ ] CLIコマンド動作検証
- [ ] 通信プロトコル確認 (TCP/IP, COM等)

### Phase 2: 基本機能実装

- [ ] Draft XML編集機能
- [ ] 潮流計算自動実行
- [ ] コンパイル自動実行
- [ ] Runtime基本制御 (起動/停止)

### Phase 3: Runtime制御実装

- [ ] スイッチ制御
- [ ] 記録制御
- [ ] 事故トリガー
- [ ] データ保存

### Phase 4: 統合・テスト

- [ ] エンドツーエンドテスト (1ケース)
- [ ] 複数ケース連続実行
- [ ] エラーハンドリング
- [ ] ログ・レポート機能

### Phase 5: 最適化

- [ ] 並列実行 (複数RTDS使用時)
- [ ] データ解析・可視化
- [ ] GUI (オプション)

-----

## 8. 今後の検討事項

### 8.1 Runtime API仕様の確定

- ベンダー提供APIライブラリの有無
- TCP/IPソケット通信の詳細
- 制御コマンド一覧

### 8.2 Draft編集の詳細

- XMLスキーマの完全理解
- コンポーネントID管理
- 接続情報の記述方法

### 8.3 データ後処理

- 安定度評価指標の自動計算
- グラフ生成
- レポート自動作成

-----

## 9. 参考資料 (確認必要)

1. RSCAD User Manual - Runtime Automation
2. RSCAD Scripting Guide (TCL/TK)
3. Draft File Format Specification
4. Runtime API Reference

-----

## 改訂履歴

|バージョン|日付|変更内容|担当|
|---------|----|----|---|
|1.0|2024-12|初版作成|-|

-----

**次のステップ**:

1. 実際のDraftファイル (.dfx) のXML構造を確認
2. RSCAD Runtime API仕様書を入手
3. 小規模プロトタイプで動作検証
