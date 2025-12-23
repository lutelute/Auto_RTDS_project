# Getting Started

RTDS自動化システムの使用開始ガイド

## 前提条件

### 1. RTDS環境

- RTDS実機またはシミュレータが利用可能であること
- RSCAD Draft/Runtime環境がインストールされていること
- RSCAD Runtime APIまたはCLIコマンドへのアクセス権限があること

### 2. Python環境

- Python 3.8以上
- pip (パッケージマネージャー)

## セットアップ手順

### 1. リポジトリのクローン

```bash
git clone <repository-url>
cd Auto_RTDS_project
```

### 2. 依存パッケージのインストール

```bash
pip install -r requirements.txt
```

### 3. ベースDraftファイルの配置

実際のRTDS Draftファイル (.dfx) を `drafts/` ディレクトリに配置します。

```bash
cp /path/to/your/draft/file.dfx drafts/base_system.dfx
```

**注意**: 現在の `drafts/base_system.dfx` はプレースホルダーです。実際のファイルに置き換えてください。

### 4. ケース設定ファイルの編集

`config/cases.json` を編集して、実行したいケースを定義します。

```json
{
  "base_draft": "drafts/base_system.dfx",
  "cases": [
    {
      "case_id": 1,
      "inverter_bus": "BUS_103",
      "inverter_P": 50.0,
      "inverter_Q": 10.0,
      "fault_location": "LINE_12_34",
      "fault_time": 5.0,
      "simulation_time": 100.0
    }
  ]
}
```

各パラメータの意味:

- `case_id`: ケース識別番号
- `inverter_bus`: インバータを接続するバス名
- `inverter_P`: インバータ有効電力 [MW]
- `inverter_Q`: インバータ無効電力 [MVar]
- `fault_location`: 事故発生箇所
- `fault_time`: 事故発生時刻 [秒]
- `simulation_time`: シミュレーション時間 [秒]

## 実行方法

### 基本実行

```bash
python -m src.main --config config/cases.json --output results/
```

### 詳細ログ出力

```bash
python -m src.main --config config/cases.json --output results/ --verbose
```

### オプション

- `--config`: 設定ファイルパス (デフォルト: config/cases.json)
- `--output`: 出力ディレクトリ (デフォルト: results/)
- `--verbose`: 詳細ログ出力

## 出力ファイル

実行後、以下のファイルが生成されます:

### 1. 編集済みDraftファイル

```
drafts/modified/case_001.dfx
drafts/modified/case_002.dfx
...
```

### 2. コンパイル済みモデル

```
compiled/case_001.so  (Linuxの場合)
compiled/case_001.dll (Windowsの場合)
...
```

### 3. シミュレーション結果

```
results/case_001_result.csv
results/case_002_result.csv
...
```

CSVファイルの構造例:

```csv
Time,Bus_103_Voltage,Bus_103_Frequency,Inverter_P,Inverter_Q,Fault_Status
0.0,1.0,60.0,50.0,10.0,0
0.01,1.0,60.0,50.0,10.0,0
...
```

### 4. 実行サマリー

```
results/summary.json
```

サマリーファイルの例:

```json
{
  "total_cases": 3,
  "completed": 3,
  "failed": 0,
  "results": [
    {
      "case_id": 1,
      "draft_path": "drafts/modified/case_001.dfx",
      "model_path": "compiled/case_001.so",
      "result_file": "results/case_001_result.csv",
      "status": "completed"
    }
  ]
}
```

## トラブルシューティング

### Draft XMLフォーマットエラー

**症状**: Draft編集時にXMLパースエラーが発生

**解決策**:
1. 実際のDraftファイル (.dfx) のXML構造を確認
2. `src/draft_editor.py` を実際の構造に合わせて修正

### RSCAD API未実装エラー

**症状**: Runtime実行時に "TODO" や "placeholder" メッセージが表示

**解決策**:
1. RSCAD Runtime API仕様書を確認
2. `src/runtime_controller.py` を実装
3. 必要に応じてベンダー提供のAPIライブラリをインストール

### 潮流計算不収束

**症状**: 潮流計算が収束しない

**解決策**:
1. ケース設定の負荷値を確認
2. インバータ容量と負荷のバランスを調整
3. ベースDraftの初期状態を確認

## 次のステップ

1. **実際のDraftファイル構造の解析**
   - 実際の .dfx ファイルを開いてXML構造を確認
   - `src/draft_editor.py` を実装

2. **RSCAD Runtime API統合**
   - ベンダードキュメントを参照
   - `src/runtime_controller.py` を実装

3. **テストケースの実行**
   - 小規模なケースで動作確認
   - 段階的に複雑なケースを追加

4. **データ解析機能の追加**
   - 結果CSVの自動解析
   - グラフ生成
   - レポート作成

## 参考資料

- [詳細仕様書](specification.md)
- RSCAD User Manual
- RSCAD Runtime API Reference (ベンダー提供)
