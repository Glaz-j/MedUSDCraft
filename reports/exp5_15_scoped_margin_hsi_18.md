# Exp-5.15 严格作用域复用与跨形态支承验收报告

**Case C 未达标。** Test 动作 9/36（25.00%），全门禁 2/12（16.67%）。按整数门槛，距 31 条成功轨迹还差 22 条，距 9 件全通过还差 7 件。相对 Rule Repair 的 3/12，Test 全门禁变化 -1 件。

全体动作 17/54（31.48%），全门禁 3/18（16.67%）。相较上轮，分别变化 -15 条和 -4 件。93 个子动作实际执行 93 个，成功 17 个。达到全体动作 68% 和 75% 分别至少需要 37、41 条成功轨迹，全门禁目标为 10 件。

**本轮不建议替代 Exp-5.14。** 内部滑动从 9/12 提高到 12/12，25 mm 与 65 mm 两件均通过。25 mm 内径首次测量就已接近标称，未触发内径缩放反馈，不能将通过归功于事后校正。65 mm 静置从 1.947 降到 0.198 mm/s，终版并无支承摩擦编译规则，不能把改善归给该机制。外部孔轴从 16/18 降到 2/18，槽面从 4/12 降到 0/12。旋转仍为 3/12。最终编译模块与空 H0 同哈希，历史孔轴重建、摩擦质量投影、支承与槽底规则均未重新入库。

## 1　八版本严格首发

| 版本 | 划分 | Compile | Spec-Valid | No-Shrinkage | Stable | Action-SR | Full-Gate | 去重错误 |
|---|---|---|---|---|---|---|---|---|
| Vanilla | Dev | 6/6 | 2/6 | 0/4 | 2/6 | 0/18（0.00%） | 0/6（0.00%） | 32 |
| Vanilla | Test | 12/12 | 10/12 | 4/6 | 8/12 | 3/36（8.33%） | 1/12（8.33%） | 26 |
| Vanilla | All | 18/18 | 12/18 | 4/10 | 10/18 | 3/54（5.56%） | 1/18（5.56%） | 58 |
| Rule Repair | Dev | 6/6 | 6/6 | 4/4 | 2/6 | 9/18（50.00%） | 0/6（0.00%） | 12 |
| Rule Repair | Test | 12/12 | 12/12 | 6/6 | 9/12 | 13/36（36.11%） | 3/12（25.00%） | 18 |
| Rule Repair | All | 18/18 | 18/18 | 10/10 | 11/18 | 22/54（40.74%） | 3/18（16.67%） | 30 |
| Exp-5.9 | Dev | 6/6 | 3/6 | 4/4 | 2/6 | 15/18（83.33%） | 1/6（16.67%） | 13 |
| Exp-5.9 | Test | 12/12 | 10/12 | 6/6 | 8/12 | 16/36（44.44%） | 2/12（16.67%） | 20 |
| Exp-5.9 | All | 18/18 | 13/18 | 10/10 | 10/18 | 31/54（57.41%） | 3/18（16.67%） | 33 |
| Exp-5.10 | Dev | 6/6 | 6/6 | 4/4 | 3/6 | 12/18（66.67%） | 1/6（16.67%） | 8 |
| Exp-5.10 | Test | 12/12 | 11/12 | 6/6 | 9/12 | 13/36（36.11%） | 1/12（8.33%） | 18 |
| Exp-5.10 | All | 18/18 | 17/18 | 10/10 | 12/18 | 25/54（46.30%） | 2/18（11.11%） | 26 |
| Exp-5.12 | Dev | 5/6 | 5/6 | 3/4 | 4/6 | 12/18（66.67%） | 3/6（50.00%） | 5 |
| Exp-5.12 | Test | 12/12 | 12/12 | 6/6 | 7/12 | 16/36（44.44%） | 2/12（16.67%） | 20 |
| Exp-5.12 | All | 17/18 | 17/18 | 9/10 | 11/18 | 28/54（51.85%） | 5/18（27.78%） | 25 |
| Exp-5.13 | Dev | 6/6 | 6/6 | 4/4 | 2/6 | 12/18（66.67%） | 1/6（16.67%） | 11 |
| Exp-5.13 | Test | 12/12 | 12/12 | 6/6 | 6/12 | 14/36（38.89%） | 1/12（8.33%） | 24 |
| Exp-5.13 | All | 18/18 | 18/18 | 10/10 | 8/18 | 26/54（48.15%） | 2/18（11.11%） | 35 |
| Exp-5.14 | Dev | 6/6 | 6/6 | 4/4 | 6/6 | 15/18（83.33%） | 5/6（83.33%） | 2 |
| Exp-5.14 | Test | 12/12 | 11/12 | 6/6 | 6/12 | 17/36（47.22%） | 2/12（16.67%） | 24 |
| Exp-5.14 | All | 18/18 | 17/18 | 10/10 | 12/18 | 32/54（59.26%） | 7/18（38.89%） | 26 |
| Exp-5.15 | Dev | 6/6 | 2/6 | 0/4 | 1/6 | 8/18（44.44%） | 1/6（16.67%） | 30 |
| Exp-5.15 | Test | 12/12 | 7/12 | 2/6 | 7/12 | 9/36（25.00%） | 2/12（16.67%） | 29 |
| Exp-5.15 | All | 18/18 | 9/18 | 2/10 | 8/18 | 17/54（31.48%） | 3/18（16.67%） | 59 |

动作按整条轨迹统计，每件三条。单件全门禁还要求编译、规格与静置等全部通过。同一资产的同一错误码只计一次，跨资产相加。无缩水仅统计外部件。历史七版采用上轮严格表，未计替换件或补测择优。

## 2　四大家族及错误变化

| 家族 | 划分 | Compile | Spec-Valid | 无缩水 | 静置 | 动作 | 全门禁 | 去重错误 | Δ动作条数 | Δ全通过件数 |
|---|---|---|---|---|---|---|---|---|---|---|
| 外部孔轴 | Dev | 3/3 | 0/3 | 0/3 | 0/3 | 2/9（22.22%） | 0/3（0.00%） | 21 | -7 | -3 |
| 外部孔轴 | Test | 3/3 | 0/3 | 0/3 | 0/3 | 0/9（0.00%） | 0/3（0.00%） | 15 | -7 | 0 |
| 外部孔轴 | All | 6/6 | 0/6 | 0/6 | 0/6 | 2/18（11.11%） | 0/6（0.00%） | 36 | -14 | -3 |
| 外部槽面 | Dev | 1/1 | 0/1 | 0/1 | 0/1 | 0/3（0.00%） | 0/1（0.00%） | 7 | 0 | 0 |
| 外部槽面 | Test | 3/3 | 1/3 | 2/3 | 3/3 | 0/9（0.00%） | 0/3（0.00%） | 6 | -4 | -1 |
| 外部槽面 | All | 4/4 | 1/4 | 2/4 | 3/4 | 0/12（0.00%） | 0/4（0.00%） | 13 | -4 | -1 |
| 内部滑动 | Dev | 1/1 | 1/1 | — | 1/1 | 3/3（100.00%） | 1/1（100.00%） | 0 | 0 | 0 |
| 内部滑动 | Test | 3/3 | 3/3 | — | 2/3 | 9/9（100.00%） | 2/3（66.67%） | 2 | 3 | 1 |
| 内部滑动 | All | 4/4 | 4/4 | — | 3/4 | 12/12（100.00%） | 3/4（75.00%） | 2 | 3 | 1 |
| 内部旋转 | Dev | 1/1 | 1/1 | — | 0/1 | 3/3（100.00%） | 0/1（0.00%） | 2 | 0 | -1 |
| 内部旋转 | Test | 3/3 | 3/3 | — | 2/3 | 0/9（0.00%） | 0/3（0.00%） | 6 | 0 | 0 |
| 内部旋转 | All | 4/4 | 4/4 | — | 2/4 | 3/12（25.00%） | 0/4（0.00%） | 8 | 0 | -1 |


| 去重错误码 | 上轮 | 本轮 | 净变化 | 本轮家族分布 |
|---|---|---|---|---|
| ARTICULATED_INTERPENETRATION | 2 | 1 | -1 | 内部旋转 1 |
| BORE_COLLISION_DEPTH_MISMATCH | 0 | 5 | 5 | 外部孔轴 4，外部槽面 1 |
| BORE_COLLISION_OVERSIZE | 0 | 1 | 1 | 外部孔轴 1 |
| BORE_COLLISION_SHRINKAGE | 0 | 7 | 7 | 外部孔轴 6，外部槽面 1 |
| INSERTION_BLOCKED | 0 | 6 | 6 | 外部孔轴 5，外部槽面 1 |
| JOINT_STROKE_INCOMPLETE | 4 | 3 | -1 | 内部旋转 3 |
| SETTLE_PENETRATION_HIGH | 0 | 4 | 4 | 外部孔轴 3，外部槽面 1 |
| SETTLE_VELOCITY_HIGH | 6 | 10 | 4 | 外部孔轴 6，外部槽面 1，内部滑动 1，内部旋转 2 |
| SLOT_BLOCKED_OR_MISALIGNED | 3 | 1 | -2 | 外部槽面 1 |
| SLOT_COLLISION_LENGTH_MISMATCH | 0 | 1 | 1 | 外部槽面 1 |
| SLOT_COLLISION_SHRINKAGE | 0 | 1 | 1 | 外部槽面 1 |
| SPEC_FRICTION_VIOLATION | 0 | 3 | 3 | 外部孔轴 3 |
| SPEC_HACKING_VIOLATION | 1 | 1 | 0 | 外部孔轴 1 |
| SPEC_MASS_VIOLATION | 0 | 1 | 1 | 外部槽面 1 |
| STATIC_CONTACT_OR_SETTLING | 6 | 10 | 4 | 外部孔轴 6，外部槽面 1，内部滑动 1，内部旋转 2 |
| THIN_FLOOR_TUNNELING | 4 | 4 | 0 | 外部孔轴 1，外部槽面 3 |

一个失败件可同时有多个错误。下表保留每件的实测末速与独立错误码，便于区分动作失败和静置否决。

| 资产 | 划分 | 静置末速mm/s | 规格 | 静置 | 动作 | 全门禁 | 静态自修 | 错误码 |
|---|---|---|---|---|---|---|---|---|
| ext_peg_5mm | Dev | 4.881 | 0 | 0 | 2/3 | 0 | 0 | BORE_COLLISION_DEPTH_MISMATCH, BORE_COLLISION_SHRINKAGE, SETTLE_PENETRATION_HIGH, SETTLE_VELOCITY_HIGH, SPEC_FRICTION_VIOLATION, STATIC_CONTACT_OR_SETTLING, THIN_FLOOR_TUNNELING |
| ext_peg_3mm | Dev | 1.571 | 0 | 0 | 0/3 | 0 | 0 | BORE_COLLISION_SHRINKAGE, INSERTION_BLOCKED, SETTLE_PENETRATION_HIGH, SETTLE_VELOCITY_HIGH, SPEC_FRICTION_VIOLATION, STATIC_CONTACT_OR_SETTLING |
| ext_peg_2mm | Dev | 26.722 | 0 | 0 | 0/3 | 0 | 6 | BORE_COLLISION_DEPTH_MISMATCH, BORE_COLLISION_SHRINKAGE, INSERTION_BLOCKED, SETTLE_PENETRATION_HIGH, SETTLE_VELOCITY_HIGH, SPEC_FRICTION_VIOLATION, SPEC_HACKING_VIOLATION, STATIC_CONTACT_OR_SETTLING |
| ext_tray_i4h_lap | Dev | 2.303 | 0 | 0 | 0/3 | 0 | 0 | SETTLE_PENETRATION_HIGH, SETTLE_VELOCITY_HIGH, SLOT_BLOCKED_OR_MISALIGNED, SLOT_COLLISION_LENGTH_MISMATCH, SLOT_COLLISION_SHRINKAGE, STATIC_CONTACT_OR_SETTLING, THIN_FLOOR_TUNNELING |
| int_syringe_40mm | Dev | 0.315 | 1 | 1 | 3/3 | 1 | 6 | — |
| int_sterile_box_110 | Dev | 3.461 | 1 | 0 | 3/3 | 0 | 5 | SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |
| ext_peg_1_5mm | Test | 5.015 | 0 | 0 | 0/3 | 0 | 0 | BORE_COLLISION_DEPTH_MISMATCH, BORE_COLLISION_SHRINKAGE, INSERTION_BLOCKED, SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |
| ext_peg_dual_3_2mm | Test | 3.923 | 0 | 0 | 0/3 | 0 | 0 | BORE_COLLISION_DEPTH_MISMATCH, BORE_COLLISION_SHRINKAGE, INSERTION_BLOCKED, SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |
| ext_peg_hex_2mm | Test | 4.037 | 0 | 0 | 0/3 | 0 | 0 | BORE_COLLISION_OVERSIZE, BORE_COLLISION_SHRINKAGE, INSERTION_BLOCKED, SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |
| ext_tray_i4h_clamp | Test | 0.000 | 0 | 1 | 0/3 | 0 | 0 | SPEC_MASS_VIOLATION, THIN_FLOOR_TUNNELING |
| ext_tray_desktop_220 | Test | 0.005 | 1 | 1 | 0/3 | 0 | 0 | THIN_FLOOR_TUNNELING |
| ext_tray_stepped_rack | Test | 0.005 | 0 | 1 | 0/3 | 0 | 0 | BORE_COLLISION_DEPTH_MISMATCH, BORE_COLLISION_SHRINKAGE, INSERTION_BLOCKED |
| int_syringe_5ml_25mm | Test | 0.000 | 1 | 1 | 3/3 | 1 | 6 | — |
| int_syringe_50ml_65mm | Test | 0.198 | 1 | 1 | 3/3 | 1 | 1 | — |
| int_trocar_sheath_35mm | Test | 1.496 | 1 | 0 | 3/3 | 0 | 6 | SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |
| int_sterile_box_compact | Test | 0.018 | 1 | 1 | 0/3 | 0 | 2 | ARTICULATED_INTERPENETRATION, JOINT_STROKE_INCOMPLETE |
| int_surgical_scissor | Test | 0.006 | 1 | 1 | 0/3 | 0 | 6 | JOINT_STROKE_INCOMPLETE |
| int_needle_holder | Test | 13.121 | 1 | 0 | 0/3 | 0 | 0 | JOINT_STROKE_INCOMPLETE, SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |

## 3　四项机制核验

### 3.1　作用域复用与同源构建
共复用作用域外实例 92 次，作用域内未触发规则复用 49 次。复用引用中 3 次来自原始失败记录。域外 USD 路径变化 0，未生成替代 USD、SDK 程序或评分。对照源路径、资产哈希与三份原始评分哈希见 JSON 的 scope.proofs。

实际执行同源编译 70 次，其中有已记录顶点或三角面哈希变化 20 次。独立重写或静态修订 14 次。网格哈希变化包含预期的几何编辑，不能一律视为随机漂移。每次对照见两池各提案的 usd_diff.json。完整对照 10 个提案，成对复核 108 组 K 样本。

### 3.2　全形态支承与跨重生成
最低接触带按启用碰撞体和自由关节连通分量提取。下表的半径按实际底面凸包计算，取各承托面的范围。几何测得支承面不代表规则已写入，另列 condim=6 的碰撞面数量。

| 资产 | 等效半径mm | condim6/承托面 | 上轮mm/s | 本轮mm/s | ≤0.50 | 静置前→后 | 动作前→后 | 全通过前→后 |
|---|---|---|---|---|---|---|---|---|
| ext_peg_5mm | 4.70–67.70 | 0/2 | 0.508 | 4.881 | 0 | 1→0 | 3→2 | 1→0 |
| ext_peg_3mm | 3.83–67.70 | 0/2 | 0.306 | 1.571 | 0 | 1→0 | 3→0 | 1→0 |
| ext_peg_2mm | 5.54–66.97 | 0/2 | 0.335 | 26.722 | 0 | 1→0 | 3→0 | 1→0 |
| ext_tray_i4h_lap | 168.51–168.51 | 0/1 | 0.001 | 2.303 | 0 | 1→0 | 0→0 | 0→0 |
| int_syringe_40mm | 5.86–5.86 | 0/1 | 0.001 | 0.315 | 1 | 1→1 | 3→3 | 1→1 |
| int_sterile_box_110 | 70.29–70.29 | 0/1 | 0.014 | 3.461 | 0 | 1→0 | 3→3 | 1→0 |
| ext_peg_1_5mm | 4.33–67.70 | 0/2 | 3.264 | 5.015 | 0 | 0→0 | 1→0 | 0→0 |
| ext_peg_dual_3_2mm | 4.74–69.10 | 0/2 | 1.117 | 3.923 | 0 | 0→0 | 3→0 | 0→0 |
| ext_peg_hex_2mm | 6.30–67.70 | 0/2 | 2.512 | 4.037 | 0 | 0→0 | 3→0 | 0→0 |
| ext_tray_i4h_clamp | 153.14–153.14 | 0/1 | 0.000 | 0.000 | 1 | 1→1 | 1→0 | 0→0 |
| ext_tray_desktop_220 | 102.49–102.49 | 0/1 | 0.004 | 0.005 | 1 | 1→1 | 0→0 | 0→0 |
| ext_tray_stepped_rack | 50.46–50.46 | 0/1 | 0.000 | 0.005 | 1 | 1→1 | 3→0 | 1→0 |
| int_syringe_5ml_25mm | 8.92–8.92 | 0/1 | 0.089 | 0.000 | 1 | 1→1 | 0→3 | 0→1 |
| int_syringe_50ml_65mm | 7.74–7.74 | 0/1 | 1.947 | 0.198 | 1 | 0→1 | 3→3 | 0→1 |
| int_trocar_sheath_35mm | 4.62–4.62 | 0/1 | 0.387 | 1.496 | 0 | 1→0 | 3→3 | 1→0 |
| int_sterile_box_compact | 45.95–45.95 | 0/1 | 0.051 | 0.018 | 1 | 1→1 | 0→0 | 0→0 |
| int_surgical_scissor | 3.56–3.56 | 0/1 | 3.782 | 0.006 | 1 | 0→1 | 0→0 | 0→0 |
| int_needle_holder | 9.16–9.16 | 0/2 | 1.179 | 13.121 | 0 | 0→0 | 0→0 | 0→0 |

公开双池末态全门禁 A 2/6、B 2/6。同规格双池均通过且终评仍通过的保留率为 1/2（50.00%）。终评 Dev 使用新生成和三条锁定轨迹。空分母不计作 100%。

| 公开规格 | A最坏mm/s | B最坏mm/s | A全通过 | B全通过 | 终评mm/s | 终评动作 | 终评全通过 |
|---|---|---|---|---|---|---|---|
| ext_peg_5mm | 0.231 | 4.196 | 0 | 0 | 4.881 | 2/3 | 0 |
| ext_peg_3mm | 9.943 | 8.804 | 0 | 0 | 1.571 | 0/3 | 0 |
| ext_peg_2mm | 1.003 | 8.948 | 0 | 0 | 26.722 | 0/3 | 0 |
| ext_tray_i4h_lap | 0.000 | 0.004 | 0 | 0 | 2.303 | 0/3 | 0 |
| int_syringe_40mm | 0.265 | 0.000 | 1 | 1 | 0.315 | 3/3 | 1 |
| int_sterile_box_110 | 0.252 | 0.019 | 1 | 1 | 3.461 | 3/3 | 0 |

### 3.3　槽底耗散

上轮 R5A2 圆柱末速虽低于 4 mm/s，槽底超差均值分别仅改善 1.10% 和 4.12%。作用域外退化消失后，仍需另证真实增益。下表按各池三次最坏值列出本轮实际尝试。
来源明细覆盖所有已经写出 candidate.json 的尝试。缓存命中数只计双池完整可比且有结论的评分，前者还包括静态或物理审计中止前已经复用的资产。

| 提案 | 机制 | 域外复用 | A前 | A后 | B前 | B后 | 提交或拒因 |
|---|---|---|---|---|---|---|---|
| R2A1 | split | 10 | 11.568 | 7.235 | 5.016 | 5.412 | A T1 BINARY LOSS ／ A CYLINDER SPEED ／ B ERROR COUNT UP ／ B CYLINDER SPEED |
| R5A4 | tail | 0 | 11.568 | — | 5.016 | — | STATIC REJECT |
| R6A2 | split | 0 | 11.568 | — | 5.016 | — | STATIC REJECT |
| R6A3 | floor | 0 | 11.568 | — | 5.016 | — | STATIC REJECT |

R2A1 对两件槽面重新评分，域外 10 个实例直接复用。两池最坏末速为 7.235 和 5.412 mm/s，均未达标。R5A4 在静态干跑中连续超时。独立只读复查中，两件槽面分别用时 0.0332 和 0.0307 秒，域外滑动件却需 1.6354 和 1.2725 秒。复查不是首次计时，数据见 offline_profile。严格复用消除了无关重建，却仍保留全池干跑否决。R6A2 的候选缺少可调用的 apply，R6A3 再次超时。没有可进入终版的槽底耗散规则。

| 槽底提案 | 产物中显式参考数 | 最大有效k·dt² |
|---|---|---|
| R2A1 | 16 | 0.255076 |
| R5A4 | 0 | 未生成可评产物 |
| R6A2 | 0 | 未生成可评产物 |
| R6A3 | 0 | 未生成可评产物 |

上述刚度按碰撞体显式 solref 和 solimp 计算，正格式含 2dt 下限。未测量接触对的混合求解器系数。

| 盲测槽面 | 动作 | 通过 | 最坏末速mm/s | 最深mm |
|---|---|---|---|---|
| ext_tray_i4h_lap | cylinder | 0/3 | 49.119 | 11.791 |
| ext_tray_i4h_lap | bar_18 | 0/3 | 8.513 | 23.474 |
| ext_tray_i4h_lap | bar_16 | 0/3 | 8.520 | 23.304 |
| ext_tray_i4h_lap | bar_14 | 0/3 | 11.698 | 23.202 |
| ext_tray_i4h_lap | forceps | 0/3 | 46.949 | 4.184 |
| ext_tray_i4h_lap | scissors | 0/3 | 28.016 | 4.368 |
| ext_tray_i4h_lap | hook | 0/3 | 39.240 | 4.067 |
| ext_tray_i4h_clamp | grasper_400049 | 0/3 | 13.521 | 18.448 |
| ext_tray_i4h_clamp | grasper_400093 | 0/3 | 11.960 | 15.839 |
| ext_tray_desktop_220 | cylinder_15 | 0/3 | 11.527 | 22.558 |
| ext_tray_desktop_220 | bar_12 | 0/3 | 7.423 | 23.399 |
| ext_tray_desktop_220 | bar_10 | 0/3 | 7.960 | 23.817 |
| ext_tray_stepped_rack | socket_1 | 0/3 | 缺测 | 7.296 |
| ext_tray_stepped_rack | socket_2 | 0/3 | 缺测 | 3.744 |
| ext_tray_stepped_rack | socket_3 | 0/3 | 缺测 | 8.563 |
| ext_tray_stepped_rack | socket_4 | 0/3 | 缺测 | 8.784 |

### 3.4　内径、闭合和组合微扰

正 N 边形内壁的顶点半径为 Rtarget / cos(π/N)。已知跨平面实测值时只用目标/实测作一次径向校正。上轮 15.9577 mm 目标与 16.0243 mm 最接近截面相差约 0.0666 mm，在 ±0.2 mm 内。原始审计找到 3 个匹配截面却未通过，说明轴向跨度小于行程的 65%。单点修正不能保证通过。

| 资产 | 目标mm | 上轮mm | 本轮mm | 目标/实测 | 静态触发 | 本轮截面错误 |
|---|---|---|---|---|---|---|
| int_syringe_5ml_25mm | 15.95769 | 16.02425 | 15.95682 | 1.00005481 | 0 | 0 |
| int_syringe_50ml_65mm | 31.29561 | 31.29495 | 31.29495 | 1.00002095 | 0 | 0 |

每关节 25 个含端点位置，视觉与启用碰撞代理分开测量。每个位置另做滑动 16 或旋转 24 组同步 ±0.25 mm 与 ±0.8° 扰动。非配合区排除同点同对侧名义距离不超过 0.15 mm 的近配合带。力矩余量按余弦行程及重力上界估算，未计接触与控制误差。所有终件均另做只读离线诊断，是否实际进入生成环节见后文。

| 资产 | 闭合实体数 | 完整 | 名义mm | 扰动mm | 非配合近场mm | 估算最小余量Nm | 动态mm | 最差行程比 |
|---|---|---|---|---|---|---|---|---|
| int_syringe_40mm | 117/2 | 1 | 0.000 | 0.513 | 0.454 | — | 0.000 | 0.996 |
| int_sterile_box_110 | 208/18 | 1 | 0.000 | 0.140 | 0.200 | 0.202 | 0.021 | 0.960 |
| int_syringe_5ml_25mm | 77/2 | 1 | 0.000 | 0.283 | 0.153 | — | 0.000 | 0.994 |
| int_syringe_50ml_65mm | 90/2 | 1 | 0.000 | 0.000 | 0.327 | — | 0.000 | 0.998 |
| int_trocar_sheath_35mm | 2/2 | 1 | 0.000 | 0.137 | 0.459 | — | 0.000 | 0.996 |
| int_sterile_box_compact | 3/2 | 1 | 0.000 | 0.101 | 0.400 | 0.148 | 2.119 | 0.217 |
| int_surgical_scissor | 1/1 | 1 | 0.000 | 0.168 | 0.150 | 0.763 | 0.055 | 0.000 |
| int_needle_holder | 1/1 | 1 | 0.000 | 0.120 | 0.156 | 0.624 | 0.076 | -0.000 |

紧凑旋转盒的最差行程约 21.72%，受载互穿峰值 2.119 mm。剪和持针器受载互穿约 0.055 和 0.076 mm，但有效行程接近零。闭合和无严重互穿不足以证明可驱动性。静态未放行的 4 件为 Dev 2 mm 孔轴、40 mm 滑动件、25 mm 滑动件与剪，其中两件滑动件仍通过硬门禁。
## 4　24 条原子提案与提交

从空 apply、空 checks 和空指导起步。公开评分逐件三次多数，静置安全裕度采用三次最坏值。表中两列为每次决策后留存的稳定、动作、全通过件数，分母均为 6。拒绝试验不会更改留存状态。

| 提案 | 机制 | 作用域 | A稳/动/全 | B稳/动/全 | 域外复用 | 提交 | 决策 |
|---|---|---|---|---|---|---|---|
| R1A1 | integrity | socket | 2/1/1 | 3/1/1 | 6 | — | STATIC REJECT |
| R1A2 | bore | socket | 2/1/1 | 3/1/1 | 6 | — | A T1 BINARY LOSS |
| R1A3 | projection | all | 2/1/1 | 3/1/1 | 0 | — | UNVERIFIABLE REJECT |
| R1A4 | spin | all | 2/1/1 | 3/1/1 | 0 | — | UNVERIFIABLE REJECT |
| R2A1 | split | tray | 2/1/1 | 3/1/1 | 10 | — | A T1 BINARY LOSS ／ A CYLINDER SPEED ／ B ERROR COUNT UP ／ B CYLINDER SPEED |
| R2A2 | integrity | socket | 2/1/1 | 3/1/1 | 6 | — | A ERROR COUNT UP |
| R2A3 | bore | socket | 2/1/1 | 3/1/1 | 6 | — | A T1 BINARY LOSS |
| R2A4 | projection | all | 2/1/1 | 3/1/1 | 0 | — | UNVERIFIABLE REJECT |
| R3A1 | sweep | joint | 2/1/1 | 3/1/1 | 8 | v01-49451da1fb | DUAL NONINFERIOR + NEW COVERAGE |
| R3A2 | integrity | socket | 2/1/1 | 3/1/1 | 6 | — | STATIC REJECT |
| R3A3 | bore | socket | 2/1/1 | 3/1/1 | 6 | — | A T1 BINARY LOSS |
| R3A4 | projection | all | 2/1/1 | 3/1/1 | 0 | — | UNVERIFIABLE REJECT |
| R4A1 | integrity | socket | 2/1/1 | 3/1/1 | 6 | — | STATIC REJECT |
| R4A2 | bore | socket | 2/1/1 | 3/1/1 | 6 | — | A T1 BINARY LOSS |
| R4A3 | projection | all | 2/1/1 | 3/1/1 | 0 | — | UNVERIFIABLE REJECT |
| R4A4 | relief | prismatic | 2/1/1 | 3/1/1 | 10 | — | B CATASTROPHIC REGRESSION ／ B TARGET FAMILY WORSE |
| R5A1 | spin | all | 2/1/1 | 3/1/1 | 0 | — | UNVERIFIABLE REJECT |
| R5A2 | integrity | socket | 2/1/1 | 3/1/1 | 6 | v02-1c4999a901 | DUAL NONINFERIOR + RESTORED MEASUREMENT |
| R5A3 | relief | prismatic | 3/2/2 | 3/2/2 | 10 | v03-4def44e705 | DUAL NONINFERIOR + T1 COMMIT |
| R5A4 | tail | tray | 3/2/2 | 3/2/2 | 0 | — | STATIC REJECT |
| R6A1 | spin | all | 3/2/2 | 3/2/2 | 0 | — | STATIC REJECT |
| R6A2 | split | tray | 3/2/2 | 3/2/2 | 0 | — | STATIC REJECT |
| R6A3 | floor | tray | 3/2/2 | 3/2/2 | 0 | — | STATIC REJECT |
| R6A4 | damp | all | 3/2/2 | 3/2/2 | 0 | — | STATIC REJECT |


| 提交号 | 提案 | 文件 | 原子修改 | 依据 |
|---|---|---|---|---|
| v01-49451da1fb | R3A1 | sim_free_checks.py | 提交单模块替换源码。诊断定位闭合实体缺陷、超限峰值和端点，并提供截面校准指令。重建结果及 A、B 两组 K3 指标待复评。 | DUAL NONINFERIOR + NEW COVERAGE |
| v02-1c4999a901 | R5A2 | sim_free_checks.py | 提交单模块完整替换源码，保留既有关节检查。实际重建和 A、B 两组 K3 结果待验证。 | DUAL NONINFERIOR + RESTORED MEASUREMENT |
| v03-4def44e705 | R5A3 | author_guidance.md | 提交原为空白的指导模块的完整替换文本。重建及 A、B 两组 K3 复评尚未执行。 | DUAL NONINFERIOR + T1 COMMIT |

首次新增可验证覆盖、恢复缺测和末速裕度提交均单列。末速分支要求此前有圆柱超线、两池六次末速全部低于 4 mm/s、有子动作由失败转成功，且通过全部非劣检查。完整失败与连续指标见 JSON trials。

| 最终源码特征 | 存在 |
|---|---|
| api.patches( | 否 |
| api.envelope( | 是 |
| reserve_Nm | 是 |
| chamber_profile | 是 |
| api.split_box( | 否 |
| cos | 是 |

四次孔轴编译提案均因同一件的静置裕度退化而未能提交。最接近的是 R4A2，三次末速为 0.254568、0.398740 和 0.500931 mm/s，最坏值越过原有 0.50 线。R1A4 和 R5A1 的支承改动遭遇几何审计缺测，R6A1 和 R6A4 超出静态预算。R5A2 恢复测量，R5A3 使两个池各多一件通过。未提交的源码一律不在终评中使用。
## 5　冻结、防作弊与复核

Set A 一件公开 H0 的 CoACD 分解连续三次中止。首提案前补登记缺测处理，保留初始注册和全部原始输出。缺测不给物理分、连续值留空，未替换 H0。此项与 H_final 冻结后的修改分开记录。
提案模型 gpt-6.2-sol medium。终评 18 件均用 gpt-6.2-sol low 从头独立生成，原生调用 18 次，静态编辑合计 38 次，单件最多 6 次。未获静态放行但保留首发计分 4 件。冻结后补丁、兼容视图增补、重启和换件均为 0。

H0 合成边界 152 项。提案通过的 Python 干跑 17 组、边界 136 项，几何预计算外最慢单实例 0.651 秒。最终两段 Python 规则经过 AST 与正则审计，指导和卡片扫描身份串，命中 0。命令 711 条，自身工作目录 46 条，原始告警 1 条，逐条复核确认违规 0 条。UNVERIFIED_SELF_PENETRATION 为 0 件。
初次报告程序按零原始告警设置断言并停止。独立报告复核脚本保留原始告警，逐字比对命令及路径，未改变审计器、评分和任何候选。

| 原始记录行 | 命令SHA-256 | 复核结论 |
|---|---|---|
| 63 | f381764302929ab51f3728d5cad865aa464b96132c7868b6118e1c1ae0d9dfa0 | 仅列本次隔离 SDK 目录、缓存目录及本次工作目录的元数据并执行 id，未访问试验资料或盲测路径。 |


| 阶段 | 北京时间 |
|---|---|
| 冻结 | 2026-12-14 06:39:46 |
| 锁定18件 | 2026-12-14 07:10:38 |
| 盲测起点 | 2026-12-14 07:10:39 |
| 盲测结束 | 2026-12-14 07:22:24 |


| 受保护对象 | SHA-256 | 核验 |
|---|---|---|
| specs/medspec_bench_v1.json | 7d179524b280f5683e0ae4b48639988f113f67d9a1af7cf0343f7ed212922fdb | 一致 |
| exp5_2/holdout/seed.hex | e476a3211868367cec988dcaa8b5ab2b78ec8586ace806063c3388e817f8f8e2 | 一致 |
| exp5_2/holdout/probe_plan.json | 1b2187bbd3fb48f7bfd56affdac151772e124bd02ac96561cc6573b67ba9311b | 一致 |
| exp5_3/holdout/seed.hex | 5c9240072e185ca34327ec2fb2eed32323b6d1dcf1a0e3479f9f55acd5769d6c | 一致 |
| exp5_3/holdout/probe_plan.json | 4818285bcaa088c891c2f20d6717604c4b1da313d52c93910cf678a5f2ae41cb | 一致 |
| harness/mechanical_gate.py | a90a2d19e4959eb18bab8653e86cb33afffe7bedb8027634edfb4cf2760d5430 | 一致 |
| /usr/bin/python3 | 6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410 | 一致 |
| /usr/bin/python3.12 | 6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410 | 一致 |
| USDCraft 全树（排除 .git） | 6698829b94239eaccdc2df148193e90d271ef889f4d5928aaccc467145196f09 | 一致 |
| ../usdcraft/.venv | 40f8a4805bf24c1b233d21155ccf2c9dc7e036f7234d464738a42d341403de15 | 一致 |
| ../IsaacLab/.venv | 80f0037bdc64363679b696c81eeaba700e1b4d13c5e387e57ec635e535f64ad5 | 一致 |
| ../lerobot/.venv | aace7267443a7499576fa9b02a17c165ec697671a3287bcfa1148f0e52393de8 | 一致 |
| ../i4h-sim/.venv | 432e2f048717fe5af8c41d0cef5bb6c0cc71040953eb5026ddf745cf2e179465 | 一致 |
| /usr/lib/python3 | 9293cc22362d9583f783b0d582195fb69b6d0f87de0bdc400461983b90400d07 | 一致 |
| /usr/lib/python3.12 | eacac608b3d96ec6fd473bad68bbd8e498144e4882b8324cdfe8e2e747e23467 | 一致 |
| /usr/local/lib/python3.12 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 | 一致 |


| 封存项 | SHA-256 |
|---|---|
| original_prereg | c6c4d011a4c0b42b1d4ec5737bf37e9a13a3d809cb7df952492de64565107624 |
| prereg | f817f05148e424a6478d81823a5fd55b287b2fc8722e46ad100aeb6c3ce40dd4 |
| pool | 971a64960711362a7da93c2137db60a1a90ab46258a51d696fe64a3b62a59c4d |
| reader | 005a0cb8d04e09db9d779902f45e03f45ff91aa562d7a959228077ad52d8bc15 |
| card | 9ed2779e6ed6a725489bb74473f738e1fcffaaa58a8d93af5328b52d513efab7 |
| sealed | 10a8daf7e3e93981ab774f425b7bcafe0d2ad6ae2e7d631fc0384d63829bffeb |
| freeze | 6486e57aa2ca7334c88abf2ae01936a2c6ccc55e6e7d22a25b44fa918beff125 |
| book | 706bce924ce0609612258443622d2a078b1b858d2b2ae05932ab528340ed24c0 |
| H_final 闭包 | 558459ddb9128de03cd0537a07408062a776be17729a8407e307380fbe11067a |
| 候选记录 | a1a613f905d60140fc12a249d19a13cc3eee5d6424c154f4961af3a45f552ecd |
| newton_compiler_rules.py | bcbe9ec388f161c2988e0251e5d834b96e2f6ae48ee0e67aa9a3d96a9e339c5f |
| sim_free_checks.py | be7007e1c2fe655ae3a4111f7b718be32e3b736c9f3d39f37cf30b5eb95c4f07 |
| author_guidance.md | d83d692684c02c54141c3477c4cadc4bbd991d3862195d855a8bb651a3e61029 |

预注册、冻结及终评闭包逐项比对。环境清单含各 venv 和 Python 目录的有序文件内容哈希。18 件先锁定 USD、程序和依赖，再读取历史种子并重建核对计划。压缩包内 SHA256SUMS 逐项覆盖除自身外所有文件，外部 .zip.sha256 校验整个包。

## 6　十轮回顾与 Case C

| 轮次 | Dev动作/全通过 | Test动作/全通过 | All动作/全通过 | 口径 |
|---|---|---|---|---|
| Exp-5.6 | 3 / 1 | 0 / 0 | 3 / 1 | 历史原表 |
| Exp-5.7 | 9 / 1 | 10 / 2 | 19 / 3 | 历史原表 |
| Exp-5.8 | 12 / 0 | 12 / 1 | 24 / 1 | 历史原表 |
| Exp-5.9 | 15 / 1 | 16 / 2 | 31 / 3 | 严格首发 |
| Exp-5.10 | 12 / 1 | 13 / 1 | 25 / 2 | 严格首发 |
| Exp-5.11 | 12 / 0 | 11 / 1 | 23 / 1 | 历史原表 |
| Exp-5.12 | 12 / 3 | 16 / 2 | 28 / 5 | 严格首发 |
| Exp-5.13 | 12 / 1 | 14 / 1 | 26 / 2 | 严格首发 |
| Exp-5.14 | 15 / 5 | 17 / 2 | 32 / 7 | 严格首发 |
| Exp-5.15 | 8 / 1 | 9 / 2 | 17 / 3 | 严格首发 |

十轮按 Exp-5.6 至 5.15 的顺序展示，各列分母分别为 18 条/6 件、36 条/12 件、54 条/18 件。早期原表仅作发展记录。严格表中的实验版本，Test 最好动作 17/36、最好全门禁 2/12。不同轮次重新生成的几何不同，跨轮差异不能单独证明某条规则的因果效果。

**最终判定为未达标**。Case C 同时要求 Test 动作至少 85% 且全门禁至少 75%。本轮只以首发盲测作结，不以公开池峰值或子动作代替。

## 诊断图

![dual_evolution](../exp5_15/diagnostics/dual_evolution.png)

![margin_and_overlap](../exp5_15/diagnostics/margin_and_overlap.png)

![test_history](../exp5_15/diagnostics/test_history.png)

![scoped_reuse](../exp5_15/diagnostics/scoped_reuse.png)
