% Lua Language Server における漸進的型付けの実装状況  
% まとめスライド  
% 2024-xx-xx

# 本資料のゴール
- Lua Language Server（LuaLS）の「漸進的型付け」サポートを俯瞰  
- Pyright（Python）・TypeScript との比較で立ち位置を把握  
- 今後の活用ポイント・課題を整理

# Lua Language Server とは
- Lua 向け LSP 実装で最も利用されている OSS  
- シンタックス解析・補完・リファクタリング支援を提供  
- バージョン 3.4.0 以降で **型チェック機能（Type Checking）** が追加  

# 漸進的型付け (Gradual Typing) とは
- 動的型付けコードに **任意の型注釈** を足していく方式  
- 型注釈がある箇所だけ静的チェック、ない箇所は `any` 的に許容  
- 代表例: TypeScript, Python + typing, Luau など

# LuaLS の型注釈サポート
- LuaDoc／EmmyLua 形式で **25 種類以上のタグ**  
  - `---@param`, `---@return`, `---@class`, `---@type` …  
- 型注釈はコメント扱い：既存 Lua 実行系へ影響なし  
- 既存コードへ “段階的” に導入できる  

# 例：関数注釈
```lua
--- Sum 2 numbers
---@param a number
---@param b number
---@return number
local function add(a, b)
  return a + b
end
```
- 注釈付き ⇒ IDE で型補完・誤用検知  
- 未注釈部分は従来どおり実行可  

# LuaLS 型チェック機能の範囲
- 基本型: `number`, `string`, `boolean`, `table`, `function`  
- テーブルを **疑似クラス** として扱う `---@class`  
- エイリアス・ユニオン型風の表現に限定対応  
- **型推論は限定的**（明示注釈が前提）  
- ランタイム型検証は行わない（IDE/CI 上の静的解析のみ）

# 他ツールとの比較
| 項目           | LuaLS        | Pyright   | TypeScript   |
| ------         | ------       | --------- | ------------ |
| 対象言語       | Lua          | Python    | JavaScript   |
| 型注釈方法     | Doc コメント | 公式構文  | 公式構文     |
| 型推論         | 限定的       | 強力      | 非常に強力   |
| 漸進的導入     | 可能         | 可能      | 可能         |
| 静的検査厳密度 | 低〜中       | 中        | 高           |

# LuaLS の強み
- **導入コスト極小**：既存 Lua にコメント追加のみ  
- LSP 機能で補完・ジャンプ精度が向上  
- LuaJIT／公式 Lua と共存可能  
- Lua スクリプト資産の保守性向上に寄与  

# LuaLS の課題
- 型システムの表現力が **TypeScript/Pyright より限定的**  
- ジェネリクス・複雑ユニオン・交差型等は未対応  
- プロジェクト全体を**完全型安全**にするレベルには未到達  
- ドキュメントが中文中心 ⇒ 英語・日本語情報は不足気味  

# 今後の展望
- GitHub issue にて **ジェネリクス／型エイリアス拡張** が議論中  
- Luau や Typed-Lua の知見取り込みの可能性  
- CI 連携（eslint-lua 等）で静的解析パイプライン強化  
- コミュニティベースで **型定義共有レジストリ** 期待  

# まとめ
- LuaLS は Lua 向け IDE 体験で事実上の標準  
- **漸進的型付け** を Doc コメントで“部分的”に実装  
- 既存 Lua コードに小さく導入しつつ保守性を高められる  
- 厳密さでは Pyright・TypeScript に劣るため、  
  - “安全性向上の補助ツール” と位置付けて活用するのが現実的  

# 参考リンク
- Lua Language Server 公式  
  https://luals.github.io/  
- GitHub: LuaLS/lua-language-server  
  https://github.com/LuaLS/lua-language-server  
- Pyright GitHub  
  https://github.com/microsoft/pyright  
- TypeScript Handbook  
  https://www.typescriptlang.org/  
