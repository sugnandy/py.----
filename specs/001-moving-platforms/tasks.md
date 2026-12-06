# Tasks: 新增左右移動平台

**Input**: Design documents from `/specs/001-moving-platforms/`

**Prerequisites**: plan.md（required）、spec.md（required for user stories）、research.md、data-model.md、quickstart.md

**Tests**: 本功能依憲章使用真人手動驗收，不新增或執行自動化測試。

**Organization**: 任務依使用者故事分組，以便獨立實作與驗收。

## Format: `[ID] [P?] [Story] Description`

- **[P]**: 可平行執行（不同檔案且不依賴未完成任務）
- **[Story]**: 使用者故事標籤，例如 US1、US2
- 每項任務都包含明確檔案路徑

## Phase 1: Setup（共用準備）

**Purpose**: 確認既有單檔遊戲基線與驗收入口

- [x] T001 確認功能實作範圍仍限定在 `class10/prjAI.py`，且不建立新模組或新套件
- [x] T002 依 `specs/001-moving-platforms/quickstart.md` 確認專案可執行指令與手動驗收順序

---

## Phase 2: Foundational（阻塞性基礎）

**Purpose**: 建立所有使用者故事共用的平台與彈簧移動狀態

**CRITICAL**: 此階段完成前不得開始使用者故事實作

- [x] T003 在 `class10/prjAI.py` 的 `Platform` 類別加入依 `specs/001-moving-platforms/data-model.md` 定義的 `rect`、`is_moving=False`、`speed=0`、`direction=1` 與藍色或綠色的 `sprite_key` 狀態
- [x] T004 在 `class10/prjAI.py` 的 `Platform.update(screen_width)` 實作水平移動、左右邊界校正與反向，並保留既有平台繼承、繪製與碰撞行為
- [x] T005 在 `class10/prjAI.py` 的 `Spring` 類別加入依 `specs/001-moving-platforms/data-model.md` 定義的 `platform` 與 `offset_x` 關聯，並實作 `follow_platform()` 更新水平座標
- [x] T006 在 `class10/prjAI.py` 的主迴圈與攝影機更新流程中整合平台更新順序：先更新平台座標，再同步彈簧，並移除重複的獨立移動平台清單流程

**Checkpoint**: Platform 與 Spring 可攜帶移動狀態及相對位置，所有使用者故事可開始實作

---

## Phase 3: User Story 1 - 遇見左右移動平台（Priority: P1）🎯 MVP

**Goal**: 分數嚴格大於 50 分後，新生成的一般平台有 25% 機率成為藍色左右移動平台

**Independent Test**: 執行 `class10/prjAI.py`，觀察分數 50 與超過 50 時的新平台抽選；確認藍色平台每幀水平移動 2 像素、碰左右邊界反向且可供玩家踩踏

### Implementation for User Story 1

- [x] T007 [US1] 在 `class10/prjAI.py` 新一般平台的初始生成、攝影機補平台與重置重建流程加入規則 `score > 50 and random.random() < 0.25`，並只設定新一般平台；起始平台與紅色特殊平台不參與抽選
- [x] T008 [US1] 在 `class10/prjAI.py` 的新一般平台建立成功時設定依 `specs/001-moving-platforms/data-model.md` 定義的 `is_moving=True`、`speed=2`、隨機方向及藍色 `sprite_key`，保留一般平台尺寸與碰撞用途
- [x] T009 [US1] 在 `class10/prjAI.py` 的藍色平台繪製流程使用 `src.png` 中座標 `(0, 36, 116, 30)` 的精靈，且在圖片不存在或切割失敗時回退為完整藍色矩形 RGB `(0, 120, 255)`
- [x] T010 [US1] 在 `class10/prjAI.py` 主迴圈呼叫所有移動平台的更新，並同步騎乘平台玩家的水平位移與平台頂部位置
- [x] T011 [US1] 在 `class10/prjAI.py` 移除或停用舊有固定機率、獨立移動平台清單與不符合分數門檻的移動平台生成路徑

**Checkpoint**: 分數門檻、25% 抽選、藍色辨識、邊界反向與一般平台碰撞用途可獨立驗證

---

## Phase 4: User Story 2 - 平台附屬物與固定平台維持正確（Priority: P2）

**Goal**: 彈簧隨移動平台同步，起始平台與紅色特殊平台維持靜止

**Independent Test**: 執行 `class10/prjAI.py`，觀察帶彈簧的藍色平台於移動與反向時保持相對位置；確認起始平台與紅色特殊平台水平位移為零

### Implementation for User Story 2

- [x] T012 [US2] 在 `class10/prjAI.py` 所有彈簧建立點保存所屬平台參照與依 `specs/001-moving-platforms/data-model.md` 定義的水平偏移 `offset_x`，並在平台更新後呼叫 `follow_platform()`
- [x] T013 [US2] 在 `class10/prjAI.py` 認定起始平台與紅色特殊平台為固定平台：建立時保持 `is_moving=False`，不得呼叫移動抽選或水平更新
- [x] T014 [US2] 在 `class10/prjAI.py` 的平台移除與攝影機清理流程同步處理彈簧，避免彈簧指向已移除平台時繼續參照畫面外或失效物件

**Checkpoint**: User Story 1 與 User Story 2 完成後可獨立驗證移動平台、彈簧與固定平台行為

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: 完成單檔範圍的最終手動驗收與文件一致性確認

- [ ] T015 執行 `specs/001-moving-platforms/quickstart.md` 的全部真人手動驗收，確認分數門檻、抽選、邊界、彈簧、固定平台與踩踏用途
- [x] T016 檢查 `class10/prjAI.py` 中移動機率為 `0.25`、門檻為嚴格 `score > 50`、移動量為 `2`，並確認沒有追溯修改既有平台
- [x] T017 檢視最終差異，確認只修改 `class10/prjAI.py` 與本功能文件中的 `specs/001-moving-platforms/tasks.md`，未新增模組、套件或自動化測試

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup（Phase 1）**: 無依賴，可立即開始
- **Foundational（Phase 2）**: 依賴 Setup 完成；阻塞所有使用者故事
- **User Story 1（Phase 3）**: 依賴 Foundational 完成
- **User Story 2（Phase 4）**: 依賴 Foundational 完成；可整合 US1 的平台行為，但仍可獨立驗證
- **Polish（Phase 5）**: 依賴兩個使用者故事完成

### User Story Dependencies

- **US1（P1）**: 可在 Foundational 完成後開始，無額外使用者故事依賴
- **US2（P2）**: 可在 Foundational 完成後開始，彈簧同步需使用 US1 建立的移動平台狀態，驗收仍可單獨進行

### Within Each User Story

- 先完成模型與狀態，再處理生成與更新
- 先完成主迴圈整合，再執行真人手動驗收
- 依優先序完成 US1後再處理 US2

---

## Parallel Opportunities

- Phase 1 的 T001 與 T002 可由不同人員平行閱讀規格與確認執行入口
- Phase 2 至 Phase 5 涵蓋單一檔案 `class10/prjAI.py`，任務間應依序執行以避免同檔案合併衝突
- US1 與 US2 在基礎完成後可由不同人員分工，但最終仍需在同一份主迴圈與清單流程中整合

## Parallel Example: User Story 1

```text
可平行閱讀與驗證：
- spec 與 quickstart 中的門檻及機率條件
- data-model 中 Platform 與 Spring 的欄位約束

實作仍集中於 class10/prjAI.py，必須依序整合以避免單檔衝突。
```

---

## Implementation Strategy

### MVP First（僅 US1）

1. 完成 Phase 1：確認實作與驗收入口
2. 完成 Phase 2：建立 Platform 與 Spring 的共用移動基礎
3. 完成 Phase 3：實作 US1
4. 停下並依 quickstart 驗證分數門檻、抽選、移動與邊界
5. 通過後再進入 US2

### Incremental Delivery

1. 完成 Setup + Foundational，確保基礎準備就緒
2. 完成 US1 並獨立驗證，交付核心移動平台體驗
3. 完成 US2 並驗證彈簧與固定平台
4. 完成 Polish，執行完整真人手動驗收

### Parallel Team Strategy

- Team completes Setup + Foundational together
- Developer A implements and validates US1
- Developer B prepares US2 Spring and fixed-platform integration
- Final integration remains in `class10/prjAI.py`

---

## Notes

- `[P]` 任務代表不同檔案且無依賴衝突；本功能因憲章限制沒有跨檔案實作平行機會
- `[US1]`、`[US2]` 標籤僅用於使用者故事階段任務
- 每項任務皆以明確檔案路徑描述
- 不新增自動化測試；驗收完成前不得勾選手動驗收任務
