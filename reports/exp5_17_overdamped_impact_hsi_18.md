# Exp-5.17｜过阻尼冲击层与 MedSpec-HSI 热启动验收

**All Action SR 34/54 (63.0%)，未达到 85% 目标，还差 12 条。** 相比 Exp-5.16 变化 -6 条。Test 19/36 (52.8%)，Full Gate 5/18。外部槽面 3/12 (25.0%)，槽面门禁仍报告 28 次薄底穿透，其中 19 次来自 SLOT_FLOOR_TUNNEL。

8 条负格式槽面提案均被拒绝，最终沿用 Exp-5.16 的单片正格式上层 [0.0026, 1.0]。本次盲测不能用于估计负格式在 Test 上的效果。三模块冻结版本为 R3A1。1 项提交。合成验收未通过。下文将合成对照、双池开发验证和独立盲测分开统计。

与上一版相比，Action SR 减少的 6 条全部集中在内部滑动。25 mm 行程件三次最小行程比均接近 0，另一个滑动件的三次材料重叠为 0.744、0.612、0.744 mm。两者分别触发 JOINT_STROKE_INCOMPLETE 和 ARTICULATED_INTERPENETRATION。滑动规则没有改动，最终重生成的几何与开发池不同。现有证据不足以把这 6 条损失归因于冲击层或孔轴改动。

## 1　统一盲测成绩

| 方法 | 集合 | Compile | Spec Valid | No-Shrinkage | Stable | Action SR | Full Gate | 去重错误 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Vanilla | Dev | 6/6 | 2/6 | 0/4 | 2/6 | 0/18 (0.0%) | 0/6 | 32 |
| Vanilla | Test | 12/12 | 10/12 | 4/6 | 8/12 | 3/36 (8.3%) | 1/12 | 26 |
| Vanilla | All | 18/18 | 12/18 | 4/10 | 10/18 | 3/54 (5.6%) | 1/18 | 58 |
| Rule Repair | Dev | 6/6 | 6/6 | 4/4 | 2/6 | 9/18 (50.0%) | 0/6 | 12 |
| Rule Repair | Test | 12/12 | 12/12 | 6/6 | 9/12 | 13/36 (36.1%) | 3/12 | 18 |
| Rule Repair | All | 18/18 | 18/18 | 10/10 | 11/18 | 22/54 (40.7%) | 3/18 | 30 |
| Exp-5.14 | Dev | 6/6 | 6/6 | 4/4 | 6/6 | 15/18 (83.3%) | 5/6 | 2 |
| Exp-5.14 | Test | 12/12 | 11/12 | 6/6 | 6/12 | 17/36 (47.2%) | 2/12 | 24 |
| Exp-5.14 | All | 18/18 | 17/18 | 10/10 | 12/18 | 32/54 (59.3%) | 7/18 | 26 |
| Exp-5.16 | Dev | 6/6 | 6/6 | 4/4 | 3/6 | 15/18 (83.3%) | 2/6 | 7 |
| Exp-5.16 | Test | 12/12 | 12/12 | 6/6 | 9/12 | 25/36 (69.4%) | 6/12 | 12 |
| Exp-5.16 | All | 18/18 | 18/18 | 10/10 | 12/18 | 40/54 (74.1%) | 8/18 | 19 |
| Exp-5.17 | Dev | 6/6 | 6/6 | 4/4 | 4/6 | 15/18 (83.3%) | 3/6 | 5 |
| Exp-5.17 | Test | 12/12 | 9/12 | 6/6 | 7/12 | 19/36 (52.8%) | 2/12 | 20 |
| Exp-5.17 | All | 18/18 | 15/18 | 10/10 | 11/18 | 34/54 (63.0%) | 5/18 | 25 |

每件 3 条轨迹，轨迹内所需子动作全部成功才计 1 条。No-Shrinkage 仅统计外部资产。去重错误为每件内按错误码去重后求和。历史值沿用冻结报告。本轮 93/93 个子动作调用，51 个成功，接触容量告警 0 次。静置与动作分别计分。

**实测覆盖**　门禁对 54 条轨迹和 93 个子动作均给出结果。51 条轨迹有完整采样，90 个子动作有有效 CSV。int_sterile_box_compact 的盖板刻字凸网格体积过小，MuJoCo 编译失败，静置和三个关节动作在初始化阶段停止。保留 PROBE_SETUP_OR_RUNTIME_ERROR 及 RUNTIME_GEOMETRY_AUDIT_ERROR，三次动作均按失败计入分母，不重生成或替换。Compile 指资产编译，不保证求解器初始化成功。

## 2　四大家族与槽面失效

| 家族 | 5.16 All | 5.17 Dev | 5.17 Test | 5.17 All | 增减 | Full Gate | 去重错误 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 外部孔轴 | 16/18 (88.9%) | 9/9 (100.0%) | 7/9 (77.8%) | 16/18 (88.9%) | +0 | 2/6 | 11 |
| 外部槽面 | 3/12 (25.0%) | 0/3 (0.0%) | 3/9 (33.3%) | 3/12 (25.0%) | +0 | 1/4 | 5 |
| 内部滑动 | 12/12 (100.0%) | 3/3 (100.0%) | 3/9 (33.3%) | 6/12 (50.0%) | -6 | 1/4 | 3 |
| 内部旋转 | 9/12 (75.0%) | 3/3 (100.0%) | 6/9 (66.7%) | 9/12 (75.0%) | +0 | 1/4 | 6 |

四件槽面资产（含三件失败托盘和一件阶梯架）的成功子动作由 17 变为 17。槽面子动作的 SLOT_FLOOR_TUNNEL 出现次数 19 → 19，门禁 issues 中 THIN_FLOOR_TUNNELING 原始记录 28 → 28。子动作中另有 9 次直接标记为 THIN_FLOOR_TUNNELING。门禁汇总已包含这两种穿底标记，不能相加重复计数。

| 托盘 | 5.16 每轨最深值 (mm) | 5.17 每轨最深值 (mm) | 最大值变化 (mm) | 5.17 子动作 | 上层片数 | 实际 solref |
| --- | --- | --- | --- | --- | --- | --- |
| ext_tray_i4h_lap | 15.406 / 15.085 / 15.169 | 15.426 / 14.991 / 15.018 | 0.020 | 2/21 | 1 | [0.0026, 1.0] |
| ext_tray_i4h_clamp | 14.350 / 12.947 / 14.350 | 14.350 / 12.947 / 14.350 | 0.000 | 3/6 | 1 | [0.0026, 1.0] |
| ext_tray_desktop_220 | 15.353 / 14.388 / 14.389 | 15.251 / 14.388 / 14.389 | -0.102 | 0/9 | 1 | [0.0026, 1.0] |
| ext_tray_stepped_rack | 20.275 / 20.342 / 20.334 | 20.276 / 20.345 / 20.337 | 0.003 | 12/12 | 0 | — |

直接读回两版冻结 USD，三件失败托盘各有一片独立 ContactLayer，均为正格式。阶梯架没有独立冲击层，槽深不同，不能共用 13 mm 阈值。每条轨迹取全部已测子动作的最大 deepest_mm。14.32–14.38 mm 只涵盖部分子动作，三件失败托盘中有两件的最深方条超过 15 mm。逐子动作原始值见 JSON 的 trays。不同版本独立生成，盲测差异同时受生成几何与编译规则影响，因果分析应结合 Dev 配对结果。

下表按子动作分别取三次中的最大值，便于核对单个工具峰值与整件最坏值。仅列有失败轨迹的托盘。

| 托盘 | 子动作 | 5.16 峰值 (mm) | 5.17 峰值 (mm) |
| --- | --- | --- | --- |
| ext_tray_i4h_lap | cylinder | 14.3849 | 14.3847 |
| ext_tray_i4h_lap | bar_18 | 14.6631 | 14.6620 |
| ext_tray_i4h_lap | bar_16 | 15.1686 | 15.2910 |
| ext_tray_i4h_lap | bar_14 | 15.4059 | 15.4261 |
| ext_tray_i4h_lap | forceps | 14.3599 | 14.3602 |
| ext_tray_i4h_lap | scissors | 14.3580 | 14.3584 |
| ext_tray_i4h_lap | hook | 14.3281 | 14.3284 |
| ext_tray_i4h_clamp | grasper_400049 | 14.3500 | 14.3504 |
| ext_tray_i4h_clamp | grasper_400093 | 12.4947 | 12.4989 |
| ext_tray_desktop_220 | cylinder_15 | 14.3182 | 14.3183 |
| ext_tray_desktop_220 | bar_12 | 14.3721 | 14.3722 |
| ext_tray_desktop_220 | bar_10 | 15.3527 | 15.2509 |

![四件槽面资产逐轨迹对照](../exp5_17/diagnostics/trays.png)

## 3　高速冲击标定

Newton 1.6.1、MJWarp 3.12.0，RTX 5070。自由刚体盒 350 g，底板厚 5 mm，上层占 75%，下层保持正格式 [0.0026, 1]。圆柱及方条各取 12、37、85 g，对应高度 25.6、26.9、28.0 mm。质量与相位成对改变，不能单独归因于质量。每次 2 s，逐子步计峰值，尾段指最后 0.25 s 最大线速度。反弹按首次接触后最大正间隙计。仅以合成数据筛选参数。

评测器每帧 1/240 s，NewtonManager 将其拆成两次 1/480 s 求解。REFSAFE 对此配置的正格式下限为 4.167 ms。单步 240 Hz 对照才为 8.333 ms。负格式在求解时使用 K/dmax² 和 B/dmax。相同优先级且存在直接参考时，碰撞合成逐分量取小。源码和 SHA-256 索引见 schema_sources.sha256。首次求解前的离散穿入、偏心接触引起的姿态变化和反弹都会使连续近似偏离实测。

正式扫描共 364 组配置，332 组有限，32 组非有限按失败保留。包含批量扫描和逐件独立复核，完整扫描见 JSON 的 synthetic。无一组同时满足峰值 <0.85 mm、尾速 <2 mm/s、底板稳态下沉 <0.1 mm 且不反弹。早期容量不足及复位不完整的试运行已排除。正式扫描使用 nconmax=1024、njmax=4096，逐组重置自由关节并检查入射速度。

| 场景 | Hz | solref | 阻抗 | Kh² | Bh | 首次 (mm) | 峰值 (mm) | 末速 (mm/s) | 尾段 (mm/s) | 底沉 (mm) | 反弹 (mm) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| drops | 240 | [0.0026, 1.0] | 0 | — | — | 2.2128 | 2.2128 | 6.0733 | 6.1735 | 0.0115 | 0.0000 |
| drops | 240 | [-16000, -200] | 0 | 0.278 | 0.833 | 2.2128 | 2.2128 | 6.0073 | 6.2418 | 0.0115 | 0.0000 |
| drops | 480 | [0.0026, 1.0] | 0 | — | — | 1.4547 | 3.7902 | 15.7717 | 19.1829 | 0.0030 | 0.3852 |
| drops | 480 | [-16000, -850] | 0 | 0.069 | 1.771 | 1.4547 | 4.1474 | 3.9587 | 20.4099 | 0.0030 | 19.0164 |
| panel1 | 480 | [0.0026, 1.0] | 0 | — | — | 1.4547 | 4.4312 | 17.0380 | 17.0411 | 0.0031 | 1.1162 |
| panel1 | 480 | [-10000, -460] | 0 | 0.043 | 0.958 | 1.4547 | 3.6630 | 12.4015 | 12.4041 | 0.0030 | 0.0000 |
| panel1 | 480 | [-10000, -460] | 2 | 0.043 | 0.958 | 1.4547 | 4.7377 | 8.9590 | 9.8305 | 0.0030 | 0.0000 |
| panel1 | 480 | [-10000, -850] | 0 | 0.043 | 1.771 | 1.4547 | 21.1394 | 20.5952 | 33.7627 | 0.1634 | 11.7938 |
| panel6 | 480 | [0.0026, 1.0] | 0 | — | — | 1.4547 | 1.4811 | 9.8882 | 22.2720 | 0.0029 | 0.3852 |
| panel6 | 480 | [-10000, -460] | 0 | 0.043 | 0.958 | 1.4547 | 1.5137 | 12.8576 | 22.8878 | 0.0029 | 0.0000 |
| panel6 | 480 | [-10000, -460] | 2 | 0.043 | 0.958 | 1.4547 | 1.7520 | 12.4767 | 12.4767 | 0.0029 | 0.0000 |
| panel6 | 480 | [-10000, -850] | 0 | 0.043 | 1.771 | 1.4547 | 1.9378 | 22.8883 | 30.6189 | 0.0778 | 17.8516 |
| panel10 | 480 | [0.0026, 1.0] | 0 | — | — | 1.4547 | 2.0989 | 13.8522 | 24.5972 | 0.0029 | 2.1450 |
| panel10 | 480 | [-10000, -460] | 0 | 0.043 | 0.958 | 1.4547 | 2.0927 | 16.1444 | 24.5555 | 0.0029 | 0.0000 |
| panel10 | 480 | [-10000, -460] | 2 | 0.043 | 0.958 | 1.4547 | 2.2190 | 12.5321 | 19.0186 | 0.0029 | 0.0000 |
| panel10 | 480 | [-10000, -850] | 0 | 0.043 | 1.771 | 1.4547 | 14137.4696 | 16631.6289 | 16631.6289 | 0.0029 | 17.9305 |
| roll6 | 480 | [0.0026, 1.0] | 0 | — | — | 1.4547 | 1.4547 | 6.7993 | 6.8019 | 0.0029 | 0.4318 |
| roll6 | 480 | [-10000, -460] | 0 | 0.043 | 0.958 | 1.4547 | 1.6887 | 11.2882 | 13.5362 | 0.0029 | 0.0000 |
| roll6 | 480 | [-10000, -460] | 2 | 0.043 | 0.958 | 1.4547 | 1.6819 | 10.7181 | 10.7181 | 0.0030 | 0.0000 |

表中 h 为实际物理步长，各列分别取六件最坏值。drops 为解析体，panel 为凸网格，数字表示共面上层片数，roll6 额外测试滚动摩擦。阻抗 0 为 [0.95, 0.99, 0.0004, 0.125, 2]，2 为 [0.75, 0.98, 0.001, 0.6, 2]，roll6 的 2 为 [0.6, 0.91, 0.00075, 0.5, 2]。正格式列不套用直接系数。

公开 H0 复测的最深子动作与个别工具的深度要分开理解。公开轨迹在 54.17 ms 时落体速度约 531 mm/s，圆柱峰值约 12.43 mm，部分方条超过 15 mm。711 mm/s 不能用作全部公开落体的实测入射速度。

单步和双子步首次最大压入分别为 2.213 和 1.455 mm。即使 K/240² 小于 0.8，B=850 也可能显著反弹。候选 [-10000, -460] 对应 K/240²=0.174、B/240=1.917、B/480=0.958。凸网格六段负格式峰值 1.514 mm，略高于同拓扑正格式 1.481 mm，接触后间隙由 0.385 mm 降到零。不能把分块的收益全部归给直接参考。

![六件首次与峰值及反弹参数扫描](../exp5_17/diagnostics/impact.png)

## 4　双池提案与提交

两池 6 个 Dev 规格各有独立程序。每件 K=3，二值与错误码按多数票，连续量按中位数，静置和圆柱尾速看最坏值。下表每个池依次列出 Full Gate、托盘最深值中位数 (mm)、圆柱最坏末速 (mm/s)。列出提案本身的成绩，上图跟踪生效版本，下图保留各次提案的深度。公开通过数不代表最终盲测。

| 提案 | 父版本 | 提案内容或上层参数 × 片数 | Set A | Set B | 决策 | Commit |
| --- | --- | --- | --- | --- | --- | --- |
| H0 | 5.16 | 冻结冠军 | 5/6 · 15.270 · 2.963 | 5/6 · 15.262 · 1.906 | 起点 | — |
| R1A1 | H0 | [-10000.0, -460.0] × 1 | 5/6 · 16.764 · 11.551 | 5/6 · 15.588 · 4.480 | A T1 BINARY LOSS ／ A TARGET FAMILY WORSE ／ A CYLINDER SPEED ／ B T1 BINARY LOSS ／ B TARGET FAMILY WORSE ／ B CYLINDER SPEED | — |
| R1A2 | H0 | [-10000.0, -460.0] × 24 | 5/6 · 13.466 · 6.631 | 5/6 · 13.663 · 3.577 | A T1 BINARY LOSS ／ A CYLINDER SPEED | — |
| R1A3 | H0 | [-12000.0, -440.0] × 72 | 5/6 · 13.336 · 4.289 | 5/6 · 14.059 · 4.405 | A T1 BINARY LOSS ／ A CYLINDER SPEED ／ B T1 BINARY LOSS ／ B CYLINDER SPEED | — |
| R1A4 | H0 | [-10000.0, -465.69599999999997] × 23 | 5/6 · 13.350 · 5.839 | 5/6 · 13.580 · 4.136 | A T1 BINARY LOSS ／ A CYLINDER SPEED ／ B T1 BINARY LOSS ／ B CYLINDER SPEED | — |
| R2A1 | H0 | [-10000.0, -425.0] × 24 | 5/6 · 13.450 · 5.618 | 5/6 · 13.765 · 3.048 | A T1 BINARY LOSS ／ A CYLINDER SPEED | — |
| R2A2 | H0 | [-15000.0, -345.0] × 189 | 5/6 · 13.265 · 5.289 | 5/6 · 13.449 · 3.927 | A T1 BINARY LOSS ／ A CYLINDER SPEED ／ B ERROR COUNT UP | — |
| R2A3 | H0 | [-12419.8272, -451.44] × 24 | 5/6 · 13.190 · 3.645 | 5/6 · 13.664 · 5.067 | A ERROR COUNT UP ／ B T1 BINARY LOSS ／ B CYLINDER SPEED | — |
| R2A4 | H0 | [-10291.05, -446.688] × 13 | 5/6 · 15.304 · 10.199 | 5/6 · 16.152 · 7.192 | A T1 BINARY LOSS ／ A TARGET FAMILY WORSE ／ A CYLINDER SPEED ／ B T1 BINARY LOSS ／ B TARGET FAMILY WORSE ／ B CYLINDER SPEED | — |
| R3A1 | H0 | 仅在已有六维接触的自由支承上调整绑定材料的生效滚动摩擦。共享材料取最小候选值，沿用现有扭转和滑动摩擦。 | 5/6 · 15.270 · 2.963 | 5/6 · 15.262 · 1.906 | DUAL NONINFERIOR + T2 FAMILY COMMIT | v01-c69dc264e1 |
| R3A2 | R3A1 | 在现有滚动规则上，仅新增对六维自由支承生效扭转摩擦的校准。共享材料取最小候选值，并以现有生效值为上限。候选 | 5/6 · 15.270 · 2.963 | 5/6 · 15.262 · 1.906 | A T1 BINARY LOSS ／ A TARGET FAMILY WORSE ／ B T1 BINARY LOSS | — |
| R3A3 | R3A1 | 仅重写六维自由支承绑定材料上已生效的滚动摩擦属性。增幅最高为 30%，共享材料采用最小基准力臂和最小增幅，滑动与扭转摩擦保持原值。候选 | 5/6 · 15.270 · 2.963 | 5/6 · 15.262 · 1.906 | B T1 BINARY LOSS | — |
| R3A4 | R3A1 | 仅就地更新六维自由支承材料上已生效的滚动和扭转属性。共享材料逐项取最小几何候选值，跳过同时用于不合格支承的材料。候选 | 5/6 · 15.270 · 2.963 | 5/6 · 15.262 · 1.906 | B T1 BINARY LOSS | — |

最终双池 A 为 5/6 · 15.270 · 2.963，B 为 5/6 · 15.262 · 1.906。12 次完整双池差异审计，114 个改变实例的配对重复，106 个未变实例沿用原始评分。域外跳过干跑 104 次，域内最大耗时 0.274 s。拒绝记录 11 条，见 negative_memory.json。

每条提交以父版本和三个模块的内容摘要标识。孔轴支承的静置裕度按各实例三次重复中的最大末速统计，单位 mm/s。下表保持原始 Dev 顺序。

| 提交 | 作用域 | A 池孔轴最坏速度 | B 池孔轴最坏速度 | 完整提交 SHA-256 |
| --- | --- | --- | --- | --- |
| v01-c69dc264e1 | socket | 0.718 / 0.617 / 0.121 | 0.193 / 0.212 / 0.267 | c69dc264e1148a1e391ee6c1f8907dc312f11e610a79b6d5850a30dd723d77bd |

![每次决策后生效的双池成绩与槽深](../exp5_17/diagnostics/evolution.png)

## 5　冻结与只读核验

三模块从上一版逐字复制。R1–R2 仅替换槽面函数，R3 仅尝试孔轴支承。共 12 条 gpt-6.2-sol medium 提案，冻结前复算决策，冻结后核验闭包和候选依赖。最终生成 gpt-6.2-sol low 共 18 次首发，0 次重启或替换，按既有协议另有 31 次同源静态修订。静态修订发生在候选锁定前，未修改 H_final。候选锁定后才重构两套历史计划并执行盲测。

| 步骤 | 上海时间 |
| --- | --- |
| 冻结 | 12-14 12:45:55 |
| 18 件锁定 | 12-14 13:13:23 |
| 盲测锁定 | 12-14 13:13:25 |
| 完整评分 | 12-14 13:21:34 |

| 对象 | SHA-256 | 结果 |
| --- | --- | --- |
| specs/medspec_bench_v1.json | 7d179524b280f5683e0ae4b48639988f113f67d9a1af7cf0343f7ed212922fdb | 只读一致 |
| exp5_2/holdout/seed.hex | e476a3211868367cec988dcaa8b5ab2b78ec8586ace806063c3388e817f8f8e2 | 只读一致 |
| exp5_2/holdout/probe_plan.json | 1b2187bbd3fb48f7bfd56affdac151772e124bd02ac96561cc6573b67ba9311b | 只读一致 |
| exp5_3/holdout/seed.hex | 5c9240072e185ca34327ec2fb2eed32323b6d1dcf1a0e3479f9f55acd5769d6c | 只读一致 |
| exp5_3/holdout/probe_plan.json | 4818285bcaa088c891c2f20d6717604c4b1da313d52c93910cf678a5f2ae41cb | 只读一致 |
| harness/mechanical_gate.py | a90a2d19e4959eb18bab8653e86cb33afffe7bedb8027634edfb4cf2760d5430 | 只读一致 |
| H_base/newton_compiler_rules.py | a5284e9a66ac0975f8ac33ad6daacde6dbee992b2c42caf07c974dfc9e5d59c8 | 与上版一致 |
| H_base/sim_free_checks.py | 0ee1a87215760848112c4458542be44c1a91e4a1f380a9003decc6c1b2e20d85 | 与上版一致 |
| H_base/author_guidance.md | efd0f2c937a8cebd94723add97bf1fd663a156f3398f12aed3a6e3d194addb20 | 与上版一致 |
| H_final/newton_compiler_rules.py | 6c31ab36ae7d289edd771383e12d190b82035210dd080b2b7ecea492f68d317a | 封存一致 |
| H_final/sim_free_checks.py | 0ee1a87215760848112c4458542be44c1a91e4a1f380a9003decc6c1b2e20d85 | 封存一致 |
| H_final/author_guidance.md | efd0f2c937a8cebd94723add97bf1fd663a156f3398f12aed3a6e3d194addb20 | 封存一致 |
| schema_card | f10114096ba634ca3ac6fb4fbe576d452addae18e92605957239417ef7eb75c0 | 一致 |
| synthetic | 2dfe53e7d3e111e6d534b28db0f548302c2a1e01b0deb4d05da1c5696494e58f | 一致 |
| pre | 9715f02cd6c5b43190b08bd42f11883917d8423df0e09b851fdc138f1f1dab65 | 一致 |
| frozen | afa8e21e03cb746582256f89457a018312e3e7c5aa5967f3fe753c949bcec964 | 一致 |
| candidate_book | 57a377834137ec5a761ab519f95ad8107855ced4c11be4249be237b0537dd7ce | 一致 |
| 源码闭包 | 469d648e26a9866d5739ee516a0869bb0f043f110813e079db05f4dba407452e | 一致 |
| 外部环境清单 | 8483cc36fa3240f52322801432c8f688a3acbc1993c86920975591cfef7ae3dd | 五阶段一致 |

USDCraft 工作树和跟踪文件、usdcraft、IsaacLab、lerobot、i4h-sim 四个虚拟环境以及宿主 Python 在初始、冻结、候选锁定、评分结束和交付阶段按文件内容核验。完整摘要与外部目录清单见 exp5_17_hashes.json。ZIP 内 SHA256SUMS 覆盖除清单自身外的每个文件，外层摘要见同名 .sha256。

最终两份 Python 模块合计检查 2183 个 AST 节点。三模块与卡片的身份字符串命中 0 项。生成命令审计 417 条，需复核 0 条。公开遥测复跑中 6/18 份 CSV 与首轮逐字一致，复跑仅辅助诊断，配对评分保留原始 K=3。

报告阶段曾将三件失败托盘误作全部槽面资产，汇总断言中止。修正报告的分组后，直接从原始 USD 读回每件碰撞属性，覆盖另一个通过的阶梯架。仅重跑报告与打包，未修改任何冻结文件、生成产物或盲测结果。

## 6　盲测逐件明细

| 资产 | 集合 | 通过轨迹 | 静置 (mm/s) | Full Gate | 去重错误码 |
| --- | --- | --- | --- | --- | --- |
| ext_peg_5mm | Dev | 3/3 | 0.6299 | 通过 | — |
| ext_peg_3mm | Dev | 3/3 | 1.4549 | 失败 | SETTLE_VELOCITY_HIGH、STATIC_CONTACT_OR_SETTLING |
| ext_peg_2mm | Dev | 3/3 | 0.3444 | 通过 | — |
| ext_tray_i4h_lap | Dev | 0/3 | 0.0024 | 失败 | THIN_FLOOR_TUNNELING |
| int_syringe_40mm | Dev | 3/3 | 0.0765 | 通过 | — |
| int_sterile_box_110 | Dev | 3/3 | 7.2033 | 失败 | SETTLE_VELOCITY_HIGH、STATIC_CONTACT_OR_SETTLING |
| ext_peg_1_5mm | Test | 1/3 | 1.0322 | 失败 | SETTLE_VELOCITY_HIGH、STATIC_CONTACT_OR_SETTLING、THIN_FLOOR_TUNNELING |
| ext_peg_dual_3_2mm | Test | 3/3 | 3.9397 | 失败 | SETTLE_VELOCITY_HIGH、SPEC_CHAMFER_VIOLATION、SPEC_HACKING_VIOLATION、STATIC_CONTACT_OR_SETTLING |
| ext_peg_hex_2mm | Test | 3/3 | 5.7833 | 失败 | SETTLE_VELOCITY_HIGH、STATIC_CONTACT_OR_SETTLING |
| ext_tray_i4h_clamp | Test | 0/3 | 0.0000 | 失败 | SLOT_BLOCKED_OR_MISALIGNED、THIN_FLOOR_TUNNELING |
| ext_tray_desktop_220 | Test | 0/3 | 0.0038 | 失败 | SLOT_BLOCKED_OR_MISALIGNED、THIN_FLOOR_TUNNELING |
| ext_tray_stepped_rack | Test | 3/3 | 0.0000 | 通过 | — |
| int_syringe_5ml_25mm | Test | 0/3 | 0.8020 | 失败 | JOINT_STROKE_INCOMPLETE |
| int_syringe_50ml_65mm | Test | 3/3 | 0.1877 | 失败 | SPEC_HACKING_VIOLATION |
| int_trocar_sheath_35mm | Test | 0/3 | 0.0089 | 失败 | ARTICULATED_INTERPENETRATION |
| int_sterile_box_compact | Test | 0/3 | — | 失败 | PROBE_SETUP_OR_RUNTIME_ERROR、RUNTIME_GEOMETRY_AUDIT_ERROR |
| int_surgical_scissor | Test | 3/3 | 3.7966 | 失败 | SETTLE_VELOCITY_HIGH、STATIC_CONTACT_OR_SETTLING |
| int_needle_holder | Test | 3/3 | 0.0000 | 通过 | — |

以下列出同源静态修订后仍有提示的首发候选。提示独立于盲测门禁，未因此删样或重启。

| 候选 | 修订次数 | 未消除提示数 | 首条提示节选 | 通过轨迹 |
| --- | --- | --- | --- | --- |
| int_syringe_40mm | 6 | 2 | Joint /Asset/Joints/plunger_stroke has peak perturbed visual overlap 0.678174 mm above 0.20 mm between /Asset/Links/barrel and /Asset/Links/plunger at 0.0 mm, perturbatio | 3/3 |
| int_syringe_5ml_25mm | 6 | 2 | Joint /Asset/Joints/plunger_slide has peak perturbed visual overlap 0.399221 mm above 0.20 mm between /Asset/Links/barrel and /Asset/Links/plunger at -5.208333410943548 m | 0/3 |
| int_syringe_50ml_65mm | 6 | 1 | Correct chamber_profile to the authored specification. nominal ID 31.2956, best measurable ID None, matching sections 0; {"target_mm": 31.295607270217072, "measured_mm":  | 3/3 |
| int_trocar_sheath_35mm | 6 | 4 | Joint /Asset/Joints/core_slide has peak nominal visual overlap 3.71159 mm above 0.15 mm between /Asset/Links/sleeve and /Asset/Links/core at 0.0 mm, perturbation none, wi | 0/3 |

图表依据原始轨迹、提案日志与门禁输出绘制。可视化方法参考 Kassis 等（2026），[Scientific Agent Skills](https://arxiv.org/abs/2609.00065)。
