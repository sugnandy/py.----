# Implementation Plan: 新增左右移動平台

**Branch**: `001-moving-platforms` | **Date**: 2026-12-06 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-moving-platforms/spec.md`

## Summary

在既有 `class10/prjAI.py` 的單檔 Pygame 遊戲中，將一般平台擴充為可選的左右移動平台；分數嚴格大於 50 分時，只對新生成的一般平台以 25% 概率設定移動屬性。移動平台維持藍色辨識外觀、每幀水平移動 2 像素並在視窗左右邊界反向。彈簧保存所屬平台參照，並在主迴圈更新平台後同步水平座標。

## Technical Context

**Language/Version**: Python 3

**Primary Dependencies**: pygame；Python 標準庫 `random`、`sys`、`os`

**Storage**: 不使用資料庫或持久化儲存；執行期間以記憶體中的物件與清單保存狀態

**Testing**: 不新增自動化測試；依憲章使用開啟 `prjAI.py` 的真人手動遊玩驗收

**Target Platform**: 桌面 Pygame 視窗

**Project Type**: 單一 Python 遊戲檔案

**Performance Goals**: 維持現有約 60 FPS 主迴圈，平台與彈簧更新保持為固定數量的 O(n) 遍歷

**Constraints**:

- 只修改 `class10/prjAI.py`
- 不新增模組、套件或第三方函式庫
- 保留既有 `Platform`、`Spring`、主迴圈與生成流程
- 移動平台與一般平台共用相同尺寸與平台碰撞用途
- 移動門檻為 `score > 50`
- 移動機率為 `25%`；起始平台與紅色特殊平台永不移動

**Scale/Scope**: 單一遊戲功能，涉及 `Platform`、`Spring`、平台生成、重置及主迴圈更新順序

## Constitution Check

_GATE: Must pass before Phase 0 research. Re-check after Phase 1 design._

- 單檔與既定技術範圍：符合，只規劃修改 `class10/prjAI.py`，僅使用 Python 與 pygame。
- 保留既有程式結構：符合，沿用現有類別、清單、攝影機與主迴圈。
- 逐項交付：符合，本階段只產生文件；實作留給 `/speckit.implement`。
- 真人手動驗收：符合，計畫不新增自動化測試，只定義手動遊玩驗收。
- 文件語言：符合，計畫與設計文件使用繁體中文。

結論：沒有憲章違規，無需例外或複雜度追蹤。

## Project Structure

### Documentation (this feature)

```text
specs/001-moving-platforms/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
└── quickstart.md
```

### Source Code (repository root)

```text
class10/
└── prjAI.py             # 本功能唯一實作與修改範圍
```

**Structure Decision**: 不建立新模組或新套件；實作仍集中在既有單一檔案中，以最小變更加入平台與彈簧狀態。

## Complexity Tracking

不適用。本計畫沒有憲章違規，也沒有為簡單單檔功能引入額外層級或替代架構。
