# 産業機器・温度制御システムの自動テストサンプル

## このサンプルの目的

産業機器の温度制御を題材に、pytestで自動テストを書く基本形を示します。
実機や実センサーは使わず、`unittest.mock.Mock`でセンサーを模擬します。

## フォルダー構成

- `src/temperature_controller.py`: テスト対象の制御プログラム（SUT）
- `tests/conftest.py`: テストで共通利用するfixture
- `tests/test_temperature_controller.py`: 自動テストコード
- `pytest.ini`: pytestの設定

## 仕様（このサンプルで仮定した仕様）

- 設定温度は初期値60.0℃。
- 安全上限温度は初期値80.0℃。
- 測定温度が設定温度未満ならヒーターをONにする。
- 測定温度が設定温度以上ならヒーターをOFFにする。
- 測定温度が安全上限を超えたらOVERHEATにする。
- センサー値が取得できない、または不正ならヒーターをOFFにする。
- 安全上限と設定温度が同じ、または安全上限の方が低い設定は受け付けない。

※これは学習用の簡略仕様です。実際の産業機器の安全設計・制御要件を代替するものではありません。

## 実行方法

Python 3.10以上を推奨します。

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
```

### macOS / Linux / WSL

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest
```

テストがすべて成功すると、`passed`と表示されます。

## テストコードの読み方

各テストは基本的に次の3段階です。

1. Arrange: センサーの戻り値など、テスト条件を準備する。
2. Act: `controller.update(sensor)`を実行する。
3. Assert: 結果が期待どおりか検証する。

このサンプルでは、次のpytest機能を使っています。

- `fixture`: テストごとに新しい制御器を用意する
- `parametrize`: 複数の温度条件を同じテストで検証する
- `Mock`: 実センサーの代わりに値や例外を返す
- `raises`: 不正な設定で例外が発生することを検証する

## テスト観点

- 設定温度より低い
- 設定温度の直前
- 設定温度ちょうど
- 設定温度より高い
- 安全上限ちょうど
- 安全上限を超える
- センサー値がNone、文字列、NaN、無限大、真偽値
- センサー読み取り時の例外
- 不正な初期設定

## テスト内容

| テスト番号 | テスト条件 | 期待結果 |  テスト関数  |   
| :--- | :--- | :--- | :--- |
| TestCase01 | 設定温度未満(20.0度) | ヒーターON | test_normal_values |
| TestCase02 | 設定温度の直前(59.9度) | ヒーターON | test_normal_values |
| TestCase03 | 設定温度と一致 | ヒーターOFF | test_normal_values |
| TestCase04 | 設定温度の直後 | ヒーターOFF | test_normal_values |
| TestCase05 | 安全上限と一致 | ヒーターOFF | test_normal_values |
| TestCase06 | 安全上限の超過 | ヒーターOFF・過熱状態 | test_exceeds_safety_limit |
| TestCase07 | 値なし | ヒーターOFF・不正値扱い | test_invalid_sensor |
| TestCase08 | 文字列 | ヒーターOFF・不正値扱い | test_invalid_sensor |
| TestCase09 | 非数 | ヒーターOFF・不正値扱い | test_invalid_sensor |
| TestCase10 | 無限大 | ヒーターOFF・不正値扱い | test_invalid_sensor |
| TestCase11 | 真偽値 | ヒーターOFF・不正値扱い | test_invalid_sensor |
| TestCase12 | 読み取り失敗 | ヒーターOFF・センサーエラー | test_sensor_exception |
| TestCase13 | 安全上限と設定温度が一致 | ValueError | test_matches_safety_limit |
| TestCase14 | 安全上限が設定温度より低い | ValueError | test_lower_safety_limit |
| TestCase15 | 負の無限大 | ヒーターOFF・不正値扱い | test_negative_infinity_sensor |
| TestCase16 | 異常からの復帰：加熱 | ヒーターOFF→ON | test_recovery_error_heating |
| TestCase17 | 異常からの復帰：読み取り失敗 | ヒーターOFF→ON | test_recovery_error_reading_failure |
| TestCase18 | 設定温度が数値ではない | ValueError | test_not_number |
| TestCase19 | 設定温度が非数 | ValueError | test_NaN |
| TestCase20 | 安全上限が無限大 | ValueError | test_limit_is_infinity |

※パラメータ化により、20条件を15個のテスト関数で検証

## テストの実施方法

GitHub Actionsでpush時に自動実行する。  
