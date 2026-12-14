# 第 5 章：医疗台架资产规格（`MedSpec-USD`）与客观评测尺子

> **研究范式**：Part 1（`USDCraft → Newton` 工程适配）+ Part 2（先建客观评测尺子 $\rightarrow$ 先测原生 `USDCraft` $\rightarrow$ 只针对真缺陷做精准修正并前后对比）。

---

## 1. Benchmark 定位与交付资产映射（`MedRecovery-Bench`）

### 丰富什么 Benchmark？客观空白在哪？
- **对标 `USDCraft` 现有评测集**：v1（`Lightwheel`）主测几何与关节轴贴合度（`Part F1 / gIoU`），v2（`DailyAct`, 60 物体）主测单物体粗粒度日常动作（折叠/挤压/倾倒）；官方 `Future plan` 明确将 **Newton 引擎支持**与**带配对物体的窄公差闭环评测（`plug-in-socket` + 真实机器人策略）**列为尚未完成的空白。
- **对标 `i4h` 现有医疗任务清单**：`i4h-workflows` 现有操作任务主要集中在 `surgical_reach_*`、`surgical_lift_*`、`scissor_pick_and_place` 与单配置 `assemble_trocar`，存在三个客观空白：① 缺乏公差连续收紧（$5 \rightarrow 3 \rightarrow 2\text{ mm}$）与受限观测闭环恢复评测；② 缺乏滑动/铰接医疗器械的连续精细操作任务；③ 硬绑定重型 Isaac Sim 6.2（16GB+ VRAM / 32GB+ RAM），无法轻量复现。
- **统一概念定位（`MedRecovery-Bench`）**：在轻量 **Isaac Lab 3.0 + Newton (Kit-less)** 上，聚焦**「医疗窄公差几何配合（Tight-Clearance Geometric Mating）」**，按物理结构统一分为**外部窄公差配合**与**内部窄公差配合**两类——两者在仿真层同源面对“视觉达标但碰撞/关节卡死”的失配矛盾，在控制层同源面对“偏轴 1–2 mm 即触发卡阻或未到位”的恢复难题。

### 两类窄公差配合资产 $\rightarrow$ 新增任务 $\rightarrow$ 对应医学问题

| 配合类型 | 优先级 | 资产配对 & 不可变规格 | 新增 Benchmark 任务 | 对应解决的真实医学问题 |
| :---: | :---: | :--- | :--- | :--- |
| **外部窄公差配合**<br>*(两分离物体)* | **P0**<br>*(必交·12.28)* | **1. 精密插销 $\leftrightarrow$ 三档公差导向孔板**<br>插销 $\varnothing 12\times 60\text{ mm}$；孔深 $20\text{ mm}$；三档孔径 **$17 / 15 / 14\text{ mm}$（5 / 3 / 2 mm 间隙）** + 35 mm 安全挡板；摩擦 `[0.5, 1.2]` | **`Trocar-Guided Precision Insertion`**<br>（窄公差穿刺/插销导向插入） | **微创外科穿刺套管（Trocar）窄通道置入与器械对接**：通道狭小且紧邻敏感禁区，防 1–2 mm 偏差盲目下压引发卡阻或误伤组织 |
| **外部窄公差配合**<br>*(两分离物体)* | **P0**<br>*(必交·1 月初)* | **2. `i4h` 3 把真实手术器械（抓钳/剪刀/电钩） $\leftrightarrow$ 窄槽归位托盘**<br>*(仅开源拉取与 Newton 自由刚体适配脚本，不重分发受限网格)* | **`Reflective Instrument Sorting & Return`**<br>（强反光异形金属器械抓取与窄槽归位） | **手术室无菌器械台副手递送与术毕清点归位**：应对强手术灯反光与重心偏移导致的夹爪滑脱重抓与窄槽对准 |
| **内部窄公差配合**<br>*(单器械内部关节)* | **P1**<br>*(必交·1 月中)* | **3. 滑动推杆医用注射器（针筒 $\leftrightarrow$ 推杆）**<br>固定针筒 + `PRISMATIC` 滑动推杆，锁死行程 **$40.0\text{ mm}$**、无自穿透 | **`Precision Syringe Plunger Actuation`**<br>（医用注射器定量推注与偏轴卡阻恢复） | **自动配液 / 麻醉 / 介入定量给药辅助**：防偏轴卡死或未推到底被误判完成导致的**给药剂量不足**临床风险 |
| **内部窄公差配合**<br>*(单器械内部关节)* | **P2**<br>*(扩展·有余力)* | **4. 翻盖式无菌器械盒（盒体 $\leftrightarrow$ 翻盖）**<br>盒体 + `REVOLUTE` 旋转铰链，开合行程 $[0^\circ, 110^\circ]$ | **`Sterile Box Open–Retrieve–Close`**<br>（无菌盒开合与多步器械取放） | **手术室无菌耗材/器械盒的自动化开启、取出与复位封闭**（多步分支任务，检验 RUA 相对状态机的优势） |

### 单资产统一 4 件套交付标准
1. `spec.json`（只读不可变规格 + SHA-256 哈希防篡改）
2. `model.py` + `model_newton.usdc`（或 `i4h` 适配脚本）
3. `verify_report.json`（静态 + 视觉/物理净径审计 + Gate 1–3 + 隐藏探针指标）
4. `probe_preview.mp4`（Newton 实际交互录像）

---

## 2. 客观防作弊评测尺子（三层验收金字塔）

1. **Layer 1：静态规范门禁**（对齐 `NVIDIA/simready-foundation` / `simready.validate`）
   - 检查 Z-up、米制单位、`UsdPhysicsRigidBodyAPI` / `MassAPI` / `CollisionAPI` 与关节绑定完整性。
2. **Layer 2：不可变规格双审计 + Newton 动态与隐藏探针**
   - **Spec Guard（防 Spec Hacking）**：直接量测编译后 USD 的**视觉几何孔径/行程**与**物理碰撞壳有效净径**，偏差超 `±0.2 mm` 或物性越界直接 fail-closed 报 `SPEC_HACKING_VIOLATION` / `COLLISION_BORE_SHRINK`；
   - **Gate 1（静态落地）**：2.0 s 静止测试，穿透 $< 1.0\text{ mm}$，终态线速度 $< 10^{-3}\text{ m/s}$，无 NaN；
   - **Gate 2（功能穿透/行程扫描）**：垂直入孔深度 $\ge 18.0\text{ mm}$（孔深 20 mm）或滑动/旋转关节全行程无卡死；
   - **Gate 3（独立隐藏探针 Hidden Holdout）**：开发期不可见的隐藏初始位姿、载荷微扰与轨迹，用 Franka + 差分 IK 实际执行抓/插/推拉测试。
3. **Layer 3：医疗台架特有指标**（借鉴 FLS / `ORBIT-Surgical`）
   - 毫米级放置/插入精度、安全禁区挡板碰撞违规率、峰值接触力、末端路径经济性（Path Length）、完成耗时。

---

## 3. 第 5 章核心主表设计（对标 `USDCraft v2` 第 6 页 Table 3，全量仅在医疗窄公差资产上同台实测）

- **评测范围**：全部方法仅在本文的**医疗窄公差几何配合资产集**（不重跑 DailyAct 日常柔体）与同一套 **Isaac Lab 3.0 + Newton (`MJWarp`)** 评测环境下同台实测，以全部候选生成尝试为分母。
- **指标继承与医疗升级**：直接沿用 `USDCraft v2` Table 3 的 `Stable (%)`、`Action SR (%)`、`Time (min)`、`Cost ($)`，并将原表针对日常柔体的主观 VLM 打分（`Condition/Physics`）替换为医疗窄公差客观硬指标：**`Spec Valid (%)`（无规格作弊合规率）**、**`Phys. Err (mm)`（物理碰撞壳净径/行程误差）** 与 **`Holdout SR (%)`（Franka 隐藏闭卷通过率）**。

| Method | External Mating *(外部窄公差配合)*<br>Spec Valid / Phys. Err / Action SR | Internal Mating *(内部窄公差配合)*<br>Stable / Action SR | Hidden Holdout<br>Franka SR ↑ | Cost / Asset<br>Time (min) / Cost ($) |
| :--- | :---: | :---: | :---: | :---: |
| **原生 `USDCraft v2`** *(无约束)* | *(实测)* | *(实测)* | *(实测)* | *(实测)* |
| **原生 `USDCraft v2` + 无约束修复** | *(实测，定量抓 Spec Hacking)* | *(实测)* | *(实测)* | *(实测)* |
| **参数化模板 + 确定性规则** *(强基线)* | *(实测)* | *(实测)* | *(实测)* | *(实测)* |
| **Ours (`Spec-Constrained USDCraft`)** | *(实测)* | *(实测)* | *(实测)* | *(实测)* |
