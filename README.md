# RTDS 系統解析自動化システム

**バージョン**: 1.0
**目的**: RTDSによる複数ケース系統解析の完全自動化

## システム概要

### 目的

- インバータ接続箇所を変更した数十ケースの系統解析を自動実行
- Draft編集 → 潮流計算 → Runtime実行 → データ収集の一連のプロセスを無人化

### 処理フロー

```
[ケース定義] → [Draft編集] → [潮流計算] → [コンパイル] → [Runtime実行] → [データ保存]
     ↓             ↓            ↓            ↓              ↓              ↓
  JSON/CSV    .dfx修正    擬似負荷配置   .so/.dll生成   事故シミュレーション  .csv/.mat
```

## システム要件

### ハードウェア/ソフトウェア

- RTDS実機またはシミュレータ
- RSCAD (Draft/Runtime環境)
- Python 3.8+
- 外部制御用API: RSCAD Runtime API または ファイルベース制御

### 必要なライブラリ

```bash
pip install -r requirements.txt
```

必要なパッケージ:
- lxml または xml.etree.ElementTree (Draft XML編集)
- pandas (ケース管理・データ処理)
- numpy, matplotlib (データ解析・可視化)

## インストール

```bash
git clone <repository-url>
cd Auto_RTDS_project
pip install -r requirements.txt
```

## 使用方法

### 1. ケース定義ファイルの作成

`config/cases.json` にケース設定を記述:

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

### 2. ベースDraftファイルの配置

ベースとなるDraftファイル (.dfx) を `drafts/` ディレクトリに配置します。

### 3. 自動化実行

```bash
python -m src.main --config config/cases.json --output results/
```

### 4. 結果の確認

- 解析結果: `results/case_XX_result.csv`
- サマリー: `results/summary.json`

## プロジェクト構成

```
Auto_RTDS_project/
├── config/                     # 設定ファイル
│   └── cases.json
├── drafts/                     # Draftファイル
│   ├── base_system.dfx
│   └── modified/               # 編集済みDraft
├── compiled/                   # コンパイル済みモデル
├── results/                    # 解析結果
├── src/                        # ソースコード
│   ├── __init__.py
│   ├── draft_editor.py         # Draft編集
│   ├── runtime_controller.py   # Runtime制御
│   └── main.py                 # メインスクリプト
├── docs/                       # ドキュメント
│   └── specification.md        # 詳細仕様書
├── requirements.txt            # Python依存パッケージ
└── README.md
```

## 主要機能

### Draft編集 (draft_editor.py)

- インバータ接続箇所の自動変更
- 擬似負荷コンポーネントの自動配置
- スイッチコンポーネントの追加

### Runtime制御 (runtime_controller.py)

- シミュレーション自動実行
- 擬似負荷スイッチ制御
- 事故シミュレーショントリガー
- データ記録・保存

### 自動化フロー (main.py)

- 複数ケースの一括処理
- エラーハンドリング
- 結果サマリー生成

## 開発状況

### Phase 1: 調査・準備

- [ ] RSCAD Runtime API仕様確認
- [ ] Draft XMLフォーマット解析
- [ ] CLIコマンド動作検証
- [ ] 通信プロトコル確認

### Phase 2: 基本機能実装

- [x] Draft XML編集機能 (スケルトン)
- [ ] 潮流計算自動実行
- [ ] コンパイル自動実行
- [x] Runtime基本制御 (スケルトン)

### Phase 3: Runtime制御実装

- [ ] スイッチ制御
- [ ] 記録制御
- [ ] 事故トリガー
- [ ] データ保存

### Phase 4: 統合・テスト

- [ ] エンドツーエンドテスト
- [ ] 複数ケース連続実行
- [ ] エラーハンドリング
- [ ] ログ・レポート機能

## ライセンス

(ライセンス情報を記載)

## 作成者

RTDS Automation Team

## 詳細ドキュメント

詳細な仕様書は [docs/specification.md](docs/specification.md) を参照してください。
