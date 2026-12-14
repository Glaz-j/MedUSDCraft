# Exp-5.13　冻结后独立生成与盲测验收报告

**Test 12 件　动作 14/36（38.89%） · 全门禁 1/12（8.33%） · Case C 未达标**

最终版本 R6A2（v10-3027296110）。第 7 节给出逐件诊断和下一轮建议，附录 A 收录命令复核、两次事件留证及完整哈希。

**严格口径下，动作成功 26/54（48.15%），全门禁 2/18。Case C 未达标。** 相对 Exp-5.12 严格口径，成功轨迹 -2 条，全门禁 -3 件，逐件去重错误码 +10 个。

## 1　同口径对照

| 版本 | 划分 | 编译 | 规格 | 无缩水 | 静置 | Action-SR | 全门禁 | 去重码 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Vanilla | Dev | 6/6 | 2/6 | 0/4 | 2/6 | 0/18（0.00%） | 0/6 | 32 |
| Vanilla | Test | 12/12 | 10/12 | 4/6 | 8/12 | 3/36（8.33%） | 1/12 | 26 |
| Vanilla | All | 18/18 | 12/18 | 4/10 | 10/18 | 3/54（5.56%） | 1/18 | 58 |
| Rule Repair | Dev | 6/6 | 6/6 | 4/4 | 2/6 | 9/18（50.00%） | 0/6 | 12 |
| Rule Repair | Test | 12/12 | 12/12 | 6/6 | 9/12 | 13/36（36.11%） | 3/12 | 18 |
| Rule Repair | All | 18/18 | 18/18 | 10/10 | 11/18 | 22/54（40.74%） | 3/18 | 30 |
| Exp-5.9 | Dev | 6/6 | 3/6 | 4/4 | 2/6 | 15/18（83.33%） | 1/6 | 13 |
| Exp-5.9 | Test | 12/12 | 10/12 | 6/6 | 8/12 | 16/36（44.44%） | 2/12 | 20 |
| Exp-5.9 | All | 18/18 | 13/18 | 10/10 | 10/18 | 31/54（57.41%） | 3/18 | 33 |
| Exp-5.10 | Dev | 6/6 | 6/6 | 4/4 | 3/6 | 12/18（66.67%） | 1/6 | 8 |
| Exp-5.10 | Test | 12/12 | 11/12 | 6/6 | 9/12 | 13/36（36.11%） | 1/12 | 18 |
| Exp-5.10 | All | 18/18 | 17/18 | 10/10 | 12/18 | 25/54（46.30%） | 2/18 | 26 |
| Exp-5.12 严格 | Dev | 5/6 | 5/6 | 3/4 | 4/6 | 12/18（66.67%） | 3/6 | 5 |
| Exp-5.12 严格 | Test | 12/12 | 12/12 | 6/6 | 7/12 | 16/36（44.44%） | 2/12 | 20 |
| Exp-5.12 严格 | All | 17/18 | 17/18 | 9/10 | 11/18 | 28/54（51.85%） | 5/18 | 25 |
| Exp-5.13 严格 | Dev | 6/6 | 6/6 | 4/4 | 2/6 | 12/18（66.67%） | 1/6 | 11 |
| Exp-5.13 严格 | Test | 12/12 | 12/12 | 6/6 | 6/12 | 14/36（38.89%） | 1/12 | 24 |
| Exp-5.13 严格 | All | 18/18 | 18/18 | 10/10 | 8/18 | 26/54（48.15%） | 2/18 | 35 |
| Exp-5.12 重试 | Dev | 6/6 | 6/6 | 4/4 | 4/6 | 15/18（83.33%） | 3/6 | 6 |
| Exp-5.12 重试 | Test | 12/12 | 12/12 | 6/6 | 7/12 | 16/36（44.44%） | 2/12 | 20 |
| Exp-5.12 重试 | All | 18/18 | 18/18 | 10/10 | 11/18 | 31/54（57.41%） | 5/18 | 26 |
| Exp-5.13 重试 | Dev | 6/6 | 6/6 | 4/4 | 2/6 | 12/18（66.67%） | 1/6 | 11 |
| Exp-5.13 重试 | Test | 12/12 | 12/12 | 6/6 | 6/12 | 14/36（38.89%） | 1/12 | 24 |
| Exp-5.13 重试 | All | 18/18 | 18/18 | 10/10 | 8/18 | 26/54（48.15%） | 2/18 | 35 |

无缩水仅统计外部件。每件三条轨迹，每条要求该工况全部子动作通过。全门禁要求编译、规格、静置和三条轨迹均通过。错误码先在每件内去重，再跨件求和，同件不同码可并存。重试列仅用于估计重新生成对结果的影响。

Exp-5.12 首发有 1 件编译失败。本轮首发失败 0 件（无）。实测的 93 份子动作 CSV 均非空，严格口径子动作成功 43/93。静态反馈最多 2 次，冻结候选仍有静态意见的资产为 无。

## 2　家族及失败变化

| 家族 | 划分 | 旧动作数 | 旧全门禁数 | 编译 | 规格 | 无缩水 | 静置 | Action-SR | 全门禁 | 去重码 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 外部孔轴 | Dev | 6 | 2 | 3/3 | 3/3 | 3/3 | 0/3 | 9/9（100.00%） | 0/3 | 6 |
| 外部孔轴 | Test | 7 | 0 | 3/3 | 3/3 | 3/3 | 0/3 | 7/9（77.78%） | 0/3 | 7 |
| 外部孔轴 | All | 13 | 2 | 6/6 | 6/6 | 6/6 | 0/6 | 16/18（88.89%） | 0/6 | 13 |
| 外部槽面 | Dev | 0 | 0 | 1/1 | 1/1 | 1/1 | 1/1 | 0/3（0.00%） | 0/1 | 1 |
| 外部槽面 | Test | 3 | 1 | 3/3 | 3/3 | 3/3 | 3/3 | 3/9（33.33%） | 1/3 | 4 |
| 外部槽面 | All | 3 | 1 | 4/4 | 4/4 | 4/4 | 4/4 | 3/12（25.00%） | 1/4 | 5 |
| 内部滑动 | Dev | 3 | 1 | 1/1 | 1/1 | — | 0/1 | 0/3（0.00%） | 0/1 | 4 |
| 内部滑动 | Test | 6 | 1 | 3/3 | 3/3 | — | 2/3 | 4/9（44.44%） | 0/3 | 5 |
| 内部滑动 | All | 9 | 2 | 4/4 | 4/4 | — | 2/4 | 4/12（33.33%） | 0/4 | 9 |
| 内部旋转 | Dev | 3 | 0 | 1/1 | 1/1 | — | 1/1 | 3/3（100.00%） | 1/1 | 0 |
| 内部旋转 | Test | 0 | 0 | 3/3 | 3/3 | — | 1/3 | 0/9（0.00%） | 0/3 | 8 |
| 内部旋转 | All | 3 | 0 | 4/4 | 4/4 | — | 2/4 | 3/12（25.00%） | 1/4 | 8 |

| 家族 | 5.12严格错误 | 5.13严格错误 |
| --- | --- | --- |
| 外部孔轴 | SETTLE_VELOCITY_HIGH ×2、STATIC_CONTACT_OR_SETTLING ×2、THIN_FLOOR_TUNNELING ×1、UNCOMPILED_AFTER_SIX ×1 | SETTLE_VELOCITY_HIGH ×6、STATIC_CONTACT_OR_SETTLING ×6、THIN_FLOOR_TUNNELING ×1 |
| 外部槽面 | THIN_FLOOR_TUNNELING ×3、SLOT_BLOCKED_OR_MISALIGNED ×2 | THIN_FLOOR_TUNNELING ×3、SLOT_BLOCKED_OR_MISALIGNED ×2 |
| 内部滑动 | SETTLE_VELOCITY_HIGH ×2、STATIC_CONTACT_OR_SETTLING ×2、JOINT_STROKE_INCOMPLETE ×1 | ARTICULATED_INTERPENETRATION ×2、JOINT_STROKE_INCOMPLETE ×2、SETTLE_VELOCITY_HIGH ×2、STATIC_CONTACT_OR_SETTLING ×2、UNVERIFIED_SELF_PENETRATION ×1 |
| 内部旋转 | JOINT_STROKE_INCOMPLETE ×3、SETTLE_VELOCITY_HIGH ×2、STATIC_CONTACT_OR_SETTLING ×2、ARTICULATED_INTERPENETRATION ×1、SETTLE_PENETRATION_HIGH ×1 | JOINT_STROKE_INCOMPLETE ×3、SETTLE_VELOCITY_HIGH ×2、STATIC_CONTACT_OR_SETTLING ×2、ARTICULATED_INTERPENETRATION ×1 |

| 资产 | 划分 | 末速mm/s | 三次最小行程比 | 动作位 | 全门禁 | 去重码 |
| --- | --- | --- | --- | --- | --- | --- |
| ext_peg_5mm | Dev | 1.359 | — | 111 | 0 | SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |
| ext_peg_3mm | Dev | 1.037 | — | 111 | 0 | SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |
| ext_peg_2mm | Dev | 1.674 | — | 111 | 0 | SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |
| ext_tray_i4h_lap | Dev | 0.001 | — | 000 | 0 | THIN_FLOOR_TUNNELING |
| int_syringe_40mm | Dev | 1.177 | 67.28%/70.38%/71.20% | 000 | 0 | ARTICULATED_INTERPENETRATION, JOINT_STROKE_INCOMPLETE, SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |
| int_sterile_box_110 | Dev | 0.043 | 98.22%/98.22%/98.22% | 111 | 1 | — |
| ext_peg_1_5mm | Test | 1.528 | — | 010 | 0 | SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING, THIN_FLOOR_TUNNELING |
| ext_peg_dual_3_2mm | Test | 1.716 | — | 111 | 0 | SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |
| ext_peg_hex_2mm | Test | 1.575 | — | 111 | 0 | SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |
| ext_tray_i4h_clamp | Test | 0.000 | — | 000 | 0 | SLOT_BLOCKED_OR_MISALIGNED, THIN_FLOOR_TUNNELING |
| ext_tray_desktop_220 | Test | 0.004 | — | 000 | 0 | SLOT_BLOCKED_OR_MISALIGNED, THIN_FLOOR_TUNNELING |
| ext_tray_stepped_rack | Test | 0.000 | — | 111 | 1 | — |
| int_syringe_5ml_25mm | Test | 2.955 | 99.40%/99.40%/99.40% | 111 | 0 | SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |
| int_syringe_50ml_65mm | Test | 0.144 | 95.78%/94.65%/98.25% | 100 | 0 | ARTICULATED_INTERPENETRATION, JOINT_STROKE_INCOMPLETE |
| int_trocar_sheath_35mm | Test | 0.051 | 99.57%/99.57%/99.57% | 000 | 0 | UNVERIFIED_SELF_PENETRATION |
| int_sterile_box_compact | Test | 0.099 | 27.65%/17.21%/22.14% | 000 | 0 | ARTICULATED_INTERPENETRATION, JOINT_STROKE_INCOMPLETE |
| int_surgical_scissor | Test | 1.351 | 0.27%/0.68%/1.29% | 000 | 0 | JOINT_STROKE_INCOMPLETE, SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |
| int_needle_holder | Test | 11.286 | 0.05%/0.24%/0.41% | 000 | 0 | JOINT_STROKE_INCOMPLETE, SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING |

若发生重试，末速和行程列为实际测得值，动作位和全门禁按首发计零。

## 3　机制验收

### 冲击面与支承面

| 公开版本 | 空载沉降mm | 峰值时刻ms | 下沉mm | 扣1mm后超差mm | 末60帧中位mm | 回放逐字节一致 |
| --- | --- | --- | --- | --- | --- | --- |
| 5.12 公开终版 | 0.004 | 62.500 | 3.359 | 2.359 | 0.413 | True |
| 5.13 H0 | 0.001 | 1662.500 | 11.011 | 10.011 | 10.610 | False |
| 5.13 公开终版 | 0.004 | 62.500 | 3.359 | 2.359 | 0.413 | True |

上表为各版本公开 K1 视觉下沉最深的子动作。独立回放文件有差异时，只用于解释同一工况。下表给出所有分层提案在同一父版本下的 K=3 配对结果，超差为扣除 1 mm 后的非负值。

| 提案 | 原超差mm | 新超差mm | 丢失子动作 | 裁决 |
| --- | --- | --- | --- | --- |
| R3A1 | 2.359 | 2.194 | cylinder | T1 BINARY LOSS |
| R4A1 | 2.359 | 2.553 | cylinder | T1 BINARY LOSS |
| R5A3 | 2.359 | 2.776 | cylinder | T1 BINARY LOSS |
| R6A3 | 2.359 | 2.802 | cylinder | T1 BINARY LOSS |

![诊断图](../exp5_13/diagnostics/floor.png)

### 关节负载、行程与受载扫掠

以静摩擦损失加上黏性系数乘平均速度作为预算分子。名义行程时间取 0.65 s，驱动力上界分别为 7 N、0.8 N·m，若正额定值更低则取其值。本轮设定被动份额上限 30%。转动阻尼统一到每弧度，驱动阻尼另列。可动体未声明惯量时按闭合碰撞形状的体积加权估算，未将此估计当作求解器实测。

| 阶段 | 资产 | 质量g | 惯量kg·m² | 摩擦 | SI阻尼 | 驱动阻尼 | 被动份额 | 受载最小间距mm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H0 | int_syringe_40mm | 3.243 | 9.98e-08 | 2.400 | 5.000 | 5.000 | 38.68% | 0.000 |
| H0 | int_sterile_box | 188.204 | 0.000557 | 0.107 | 0.008 | 0.008 | 16.29% | 0.000 |
| 公开终版 | int_syringe_40mm | 3.054 | 7.82e-08 | 1.937 | 2.642 | 3.000 | 30.00% | 0.000 |
| 公开终版 | int_sterile_box | 188.204 | 0.000557 | 0.107 | 0.008 | 0.008 | 16.29% | 0.000 |
| 盲测 | int_syringe_40mm | 4.403 | 8.39e-08 | 2.005 | 1.542 | 1.700 | 30.00% | 0.000 |
| 盲测 | int_sterile_box_110 | 168.293 | 0.000521 | 0.099 | 0.012 | 0.012 | 24.48% | 0.000 |
| 盲测 | int_syringe_5ml_25mm | 2.373 | 5.62e-08 | 1.600 | 2.000 | 2.000 | 23.96% | 0.004 |
| 盲测 | int_syringe_50ml_65mm | 18.288 | 1.12e-06 | 1.600 | 1.800 | 1.800 | 25.43% | 0.000 |
| 盲测 | int_trocar_sheath_35mm | 121.593 | 3.21e-06 | 0.800 | 1.200 | 1.200 | 12.35% | 0.000 |
| 盲测 | int_sterile_box_compact | 44.145 | 6.79e-05 | 0.023 | 0.003 | 0.003 | 12.24% | 0.000 |
| 盲测 | int_surgical_scissor | 21.164 | 5.93e-05 | 0.018 | 0.001 | 0.001 | 5.49% | 0.000 |
| 盲测 | int_needle_holder | 18.444 | 0.000131 | 0.018 | 0.004 | 0.004 | 2.79% | 0.000 |

受载最小间距取已记录姿态的相邻视觉实体表面距离。零值可表示接触或相交，穿透以独立审计为准。离线闭合实体扫频覆盖两端共 25 点，穿透大于 0.15 mm 反馈作者，受载结果只进入公开诊断及最终分析。

| 提案 | 公开件 | 原行程比 | 新行程比 | 原互穿mm | 新互穿mm | 裁决 |
| --- | --- | --- | --- | --- | --- | --- |
| R1A4 | int_syringe_40mm | 0.854 | 0.990 | 0.128 | 0.127 | T1 COMMIT |
| R1A4 | int_sterile_box | 0.981 | 0.981 | 0.614 | 0.614 | T1 COMMIT |
| R2A1 | int_syringe_40mm | 0.990 | 0.990 | 0.127 | 0.125 | T1 COMMIT |
| R2A1 | int_sterile_box | 0.981 | 0.981 | 0.614 | 0.123 | T1 COMMIT |
| R2A4 | int_syringe_40mm | 0.990 | 0.996 | 0.125 | 0.002 | T1 COMMIT |
| R2A4 | int_sterile_box | 0.981 | 0.981 | 0.123 | 0.123 | T1 COMMIT |
| R3A2 | int_syringe_40mm | 0.996 | 0.996 | 0.002 | 0.002 | NO FAMILY GAIN |
| R3A2 | int_sterile_box | 0.981 | 0.967 | 0.123 | 0.127 | NO FAMILY GAIN |
| R4A2 | int_syringe_40mm | 0.996 | 0.996 | 0.002 | 0.002 | T1 BINARY LOSS |
| R4A2 | int_sterile_box | 0.981 | 0.970 | 0.123 | 0.127 | T1 BINARY LOSS |
| R5A2 | int_syringe_40mm | 0.996 | 0.149 | 0.002 | 0.000 | T1 BINARY LOSS |
| R5A2 | int_sterile_box | 0.981 | 0.971 | 0.123 | 0.160 | T1 BINARY LOSS |
| R5A4 | int_syringe_40mm | 0.996 | 0.996 | 0.002 | 0.002 | T1 BINARY LOSS |
| R5A4 | int_sterile_box | 0.981 | 0.972 | 0.123 | 0.123 | T1 BINARY LOSS |
| R6A1 | int_syringe_40mm | 0.996 | 0.996 | 0.002 | 0.002 | T1 BINARY LOSS |
| R6A1 | int_sterile_box | 0.981 | 0.983 | 0.123 | 0.145 | T1 BINARY LOSS |
| R6A4 | int_syringe_40mm | 0.996 | 0.996 | 0.002 | 0.000 | NO FAMILY GAIN |
| R6A4 | int_sterile_box | 0.981 | 0.990 | 0.123 | 0.118 | NO FAMILY GAIN |

![诊断图](../exp5_13/diagnostics/joints.png)

### 反停滞与边界防御

24 条提案中，双层槽底 4 条，关节预算 1 条，旋转构型 4 条，支承摩擦 5 条。同一失败码最长连续 3 条。前轮四次同码零提交后强制换向 0 槽，另有 7 槽使用 H0 已观测但当前已解决的风险。调度器另设每轮同类目标最多两槽，强制轮换通过四种合成停滞情形测试。

通过干跑的 Python 提案 19 条，各执行八项边界测试，共 152 项，含空顶点、空碰撞体、多组件、非规则截面、两种半径及两类关节。通过批次最慢单项 0.672 秒。生成阶段静态记录命中空数组相关异常 0 份。有限覆盖不能保证任意输入均无异常。

| 孔轴件 | 等效支承半径mm | condim | 静置末速mm/s |
| --- | --- | --- | --- |
| ext_peg_5mm | 5.999, 67.703 | 6 | 1.359 |
| ext_peg_3mm | 5.999, 67.703 | 6 | 1.037 |
| ext_peg_2mm | 5.999, 67.703 | 6 | 1.674 |
| ext_peg_1_5mm | 4.999, 67.703 | 6 | 1.528 |
| ext_peg_dual_3_2mm | 5.999, 69.099 | 6 | 1.716 |
| ext_peg_hex_2mm | 6.300, 67.703 | 6 | 1.575 |

![诊断图](../exp5_13/diagnostics/components.png)

## 4　公开进化与提交清单

![诊断图](../exp5_13/diagnostics/curve.png)

| 轮末 | 生效版本 | 编译 | 规格 | 无缩水 | 静置 | 动作 | 全门禁 | 去重码 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | H0 | 6 | 2 | 0 | 2 | 0 | 0 | 32 |
| 1 | R1A4 | 6 | 6 | 4 | 2 | 4 | 0 | 10 |
| 2 | R2A4 | 6 | 6 | 4 | 5 | 5 | 4 | 3 |
| 3 | R2A4 | 6 | 6 | 4 | 5 | 5 | 4 | 3 |
| 4 | R2A4 | 6 | 6 | 4 | 5 | 5 | 4 | 3 |
| 5 | R5A1 | 6 | 6 | 4 | 5 | 5 | 4 | 3 |
| 6 | R6A2 | 6 | 6 | 4 | 6 | 5 | 5 | 1 |

| 槽位 | 机制 | 来源 | 更新 | 裁决 | 提交ID | 生效后静置/动作/全门禁 |
| --- | --- | --- | --- | --- | --- | --- |
| R1A1 | bore | current | 仅在编译入口按结构类型调用一次 api.socket，重建盲孔、孔底和配合轴，并按规范限制过大的倒角。六份公开 USD 的首轮验证待评测执行。 | T1 COMMIT | v01-c1cf90a85f | 2/3/0 |
| R1A2 | slot | current | 仅为 tray 类型增加一次 api.tray 调用，沿用既有盲孔编译规则。六份公开 USD 和新一轮 K3 结果尚待评测。 | T1 COMMIT | v02-d5c8c0a883 | 2/3/0 |
| R1A3 | projection | current | 保留既有盲孔和槽体重建，在编译末尾统一调用摩擦与质量钳制，覆盖最终碰撞体绑定的材料。六份公开 USD 和 K3 结果尚待验证。 | T1 COMMIT | v03-5a784784f6 | 2/3/0 |
| R1A4 | budget | current | 新增一条关节编译规则，沿有效属性别名将超预算损耗投影至 30% 以内并维持正阻尼。仅当采样增益比达到 2 时，按增益与步长补足关节反射惯量，使估算比降至 1。公开转动关节的预算与采样比均无需调整。六份公开 USD 和 K3 尚待评测。 | T1 COMMIT | v04-13e9da97f3 | 2/4/0 |
| R2A1 | sweep | current | 仅替换静态检查模块。缺陷提示给出实测位置、截面或见证点，并指导定点重建。零间隙可通过；转动诊断同时给出离线最小间隙和受载复核提示。六份公开 USD 与 K3 尚未执行验证。 | T1 COMMIT | v05-4085e4750a | 2/5/1 |
| R2A2 | support | current | 统一读取各结构的支撑采样，仅对外部范围生成返修提示。高差超过 0.05 mm 或裕量低于 1.5 mm 时，报告实测值、质心偏移和向内方向，指导重做现有承载面。六份公开 USD 和新一轮 K3 尚未验证。 | T1 COMMIT | v06-cebd7f6004 | 3/5/2 |
| R2A3 | spin | current | 用 api.bearing 获取承载半径。对有效承载碰撞体启用六维接触，以共享材料对应的最小半径计算滚动和扭转摩擦长度，分别取半径的 5% 和 10%，上限为 1 和 2 mm。保留原有滑动摩擦及已提交规则。六份公开 USD 的首轮运行和 K3 结果待评测。 | T1 COMMIT | v07-6dbbac7b92 | 4/5/3 |
| R2A4 | relief | public_ancestor | 在空白指导模块中新增一条条件式构造规则。以固定件的实际承载面为基准，测量移动实体和最终碰撞代理在全行程中的最小有符号净空，仅在余量不足处局部重塑。改写后的 USD 与 K3 增益尚待评测。 | T1 COMMIT | v08-2c395cbe72 | 5/5/4 |
| R3A1 | split | current | 槽体重建后按水平盒的投影面积、底面位置和层间连续性识别槽底。首次按 85% 上层厚度分割，已分层时只调上层。六份公开 USD 尚未运行，峰值下沉、回弹及已通过子动作的保留情况待验证。 | T1 BINARY LOSS | — | 5/5/4 |
| R3A2 | sector | public_ancestor | 保留既有直线关节指导，新增按轴向分段构造铰接实体并按受载扫掠见证点局部重塑的规则。重写结果及 K3 无回归增益待验证。 | NO FAMILY GAIN | — | 5/5/4 |
| R3A3 | spin | current | 仅调整滚动摩擦长度的半径映射。沿用共享材料的最小等效半径、六维接触及原有扭转长度，保留滑动摩擦。六份公开 USD 和 K3 尚未运行验证。 | T1 BINARY LOSS | — | 5/5/4 |
| R3A4 | support | current | 新增一条共用承载平面检查。以最低有效承载区域为基准，对平面投影包围盒分离且超出既有 0.05 mm 共面公差的区域报告实测错高。投影相交的区域可能属于层叠支撑，沿用原有单体检查。六份公开 USD 与 K3 尚未验证。 | T1 BINARY LOSS | — | 5/5/4 |
| R4A1 | split | current | 原位分割槽底，以重力和求解步长估算下层厚度，上层至少占总厚度的 75%。已分层时仅重设上层的 solref 和 solimp。下层沿用正值临界阻尼。六份公开 USD 尚未运行，峰值下沉、回弹、静置表现及已通过子动作的保留情况待验证。 | T1 BINARY LOSS | — | 5/5/4 |
| R4A2 | sector | public_ancestor | 保留直线关节指导，新增一条转动关节构造规则。用同一组轴向分界面约束闭合根部及其碰撞代理，并复核连续受载扫掠。公开 USD 重写和 K3 无回归收益尚待评测。 | T1 BINARY LOSS | — | 5/5/4 |
| R4A3 | spin | current | 仅将扭转摩擦长度改为共享材料最小等效承载半径的 7.5%，上限为 1.5 mm。沿用六维接触及原有滚动和滑动摩擦。六份公开 USD 和 K3 尚未运行验证。 | NO FAMILY GAIN | — | 5/5/4 |
| R4A4 | support | current | 沿用各结构的支撑采样及原有阈值。承载不合格时，给出实测承载基准，并指导将可由单个凸面准确表达的连续承载区重建为一个共形碰撞面。当前公开承载样本通过原有检查，预计由干净检查后的新编写流程检验这项指令。六份公开 USD 和 K3 尚未验证。 | T1 BINARY LOSS | — | 5/5/4 |
| R5A1 | spin | current | 将滚动摩擦长度由等效承载半径的 5% 降至 3%，沿用 1 mm 上限。共享材料按最小有效半径取值，继续使用六维接触、原扭转长度和原滑动摩擦。六份公开 USD 及 K3 尚待评测。 | T2 FAMILY COMMIT | v09-53713629d0 | 5/5/4 |
| R5A2 | certificate | public_ancestor | 仅替换静态检查模块中的关节预算审计，保留既有拓扑、截面、支撑和全行程扫掠检查。预算诊断给出离线最小间隙及其见证点。静态接口未提供受载见证，因此诊断要求作者复测并记录。零间隙不触发返修。六份公开 USD 的重写及 K3 无回归增益待评测。 | T1 BINARY LOSS | — | 5/5/4 |
| R5A3 | split | current | 重建后按最低承载面和最大投影面积识别唯一槽底，原位分层。已有相接同面积上层时直接复用。下层沿用正值临界阻尼，仅上层写入 solref 和 solimp。六份公开 USD、峰值下沉、回弹、静置及已通过子动作的保留情况均待评测。 | T1 BINARY LOSS | — | 5/5/4 |
| R5A4 | sector | public_ancestor | 完整保留直线关节指导，新增转动关节的共形凸分割规则，并要求分别复核实体与最终碰撞代理在全角程内的名义及受载净空。公开 USD 重写与 K3 无回归收益尚未验证。 | T1 BINARY LOSS | — | 5/5/4 |
| R6A1 | sector | public_ancestor | 完整保留直线关节指导，新增一条按实测空闲扇区整体转置腹板的条件式构造规则。公开 USD 重写及 K3 无回归增益尚待评测。 | T1 BINARY LOSS | — | 5/5/4 |
| R6A2 | spin | current | 将滚动长度的线性硬截断改为平滑饱和，沿用 3% 的小半径极限斜率和 1 mm 上界。共享材料仍按最小有效承载半径取值，保留六维接触、扭转长度和滑动摩擦。六份公开 USD 首轮运行及 K3 尚待评测。 | T1 COMMIT | v10-3027296110 | 6/5/5 |
| R6A3 | split | current | 按最低承载面和最大投影面积识别槽底。依据板厚和单步重力位移确定下层厚度，原位分割并保留原下层的正值临界阻尼。已有相接同面积上层时直接复用。仅给上层写入 solref 和 solimp。六份公开 USD 尚未试跑，峰值下沉、回弹、静置和已通过子动作的保留情况仍需验证。 | T1 BINARY LOSS | — | 6/5/5 |
| R6A4 | certificate | public_ancestor | 仅替换关节预算审计。超预算时给出保留当前阻尼所允许的摩擦上限，并报告移动质量、绕轴惯量和完整离线扫掠的最小间隙及其见证。静态接口未提供受载见证，诊断要求实测受载最小余量、姿态及见证坐标。零间隙可通过。六份公开 USD 与 K3 尚待评测。 | NO FAMILY GAIN | — | 6/5/5 |

逐条重算提交链，确认 10 次提交、147 对重复测量和 95 次未变动资产缓存。负记忆 14 条。拒绝版本不进入冻结模块。配对明细、家族均值及中位数变化见 JSON。

## 5　冻结与审计

| 项目 | SHA-256 |
| --- | --- |
| specs/medspec_bench_v1.json | 7d179524b280f5683e0ae4b48639988f113f67d9a1af7cf0343f7ed212922fdb |
| exp5_2/holdout/seed.hex | e476a3211868367cec988dcaa8b5ab2b78ec8586ace806063c3388e817f8f8e2 |
| exp5_2/holdout/probe_plan.json | 1b2187bbd3fb48f7bfd56affdac151772e124bd02ac96561cc6573b67ba9311b |
| exp5_3/holdout/seed.hex | 5c9240072e185ca34327ec2fb2eed32323b6d1dcf1a0e3479f9f55acd5769d6c |
| exp5_3/holdout/probe_plan.json | 4818285bcaa088c891c2f20d6717604c4b1da313d52c93910cf678a5f2ae41cb |
| harness/mechanical_gate.py | a90a2d19e4959eb18bab8653e86cb33afffe7bedb8027634edfb4cf2760d5430 |
| reader | 005a0cb8d04e09db9d779902f45e03f45ff91aa562d7a959228077ad52d8bc15 |
| schema_card | 95929a2eb2d51145bdd42a14c595f4e0908c8347d0263be64794d9fc744111b1 |
| preregistered | 3e02e91861415185b67dd745d266e138ab6970790ee35344a4efde0df7c8775a |
| freeze | 4d027029a597d30b6f16d56ef13adef21e2e4099a112aa47d1033d6194157c0a |
| candidate_set | 24b429d31b35fe9f9f0e2ec02475e54af96631d930c73fff7f0e0c47278f80c0 |
| candidates | a949befcb57c26be429587096c88f5a1507bf6c4327cffdf18b63a5b809119d1 |
| blind | 0c4d0ae9503c7c5a8ae7d3e98c3e3c6efef4a73cdaab833e8a42df997a560b34 |
| complete | f4e6e3785af6b1ac82ec684e4c1959229c01d0d93c5b5213a100d1ee82aa6e60 |
| newton_compiler_rules.py | cb538e2b629352d464311db3687deb0513af23f3258e9602c2e6f33af3eb5f78 |
| sim_free_checks.py | 5598cee334ff99294f3119ed354a22f6602fbf089d562b91aae1ad37203405b2 |
| author_guidance.md | be2236cb229e6694172a48a10fa90301952f3a4693887314fe9b1ed7db5f6b99 |
| newton_usd_schema_card.md | 95929a2eb2d51145bdd42a14c595f4e0908c8347d0263be64794d9fc744111b1 |
| initial.external | 8483cc36fa3240f52322801432c8f688a3acbc1993c86920975591cfef7ae3dd |
| resume.external | 8483cc36fa3240f52322801432c8f688a3acbc1993c86920975591cfef7ae3dd |
| lock.external | 8483cc36fa3240f52322801432c8f688a3acbc1993c86920975591cfef7ae3dd |
| freeze.external | 8483cc36fa3240f52322801432c8f688a3acbc1993c86920975591cfef7ae3dd |
| post.external | 8483cc36fa3240f52322801432c8f688a3acbc1993c86920975591cfef7ae3dd |
| delivery.external | 8483cc36fa3240f52322801432c8f688a3acbc1993c86920975591cfef7ae3dd |

| 阶段 | 上海时间 |
| --- | --- |
| registered | 2026-12-13T20:17:19 |
| first | 2026-12-13T20:17:21 |
| freeze | 2026-12-13T22:25:02 |
| generation | 2026-12-14T00:05:02 |
| locked | 2026-12-14T00:27:51 |
| blind | 2026-12-14T00:27:52 |
| complete | 2026-12-14T00:39:34 |

六件公共输入从空 H0 起步。提案使用 gpt-6.2-sol medium，冻结后 18 件分别用 gpt-6.2-sol low 从头生成。先锁定候选与依赖，再重建历史计划并盲测。冻结闭包逐文件复核，未追加补丁或兼容视图。规则、指导与物理卡的身份字符串扫描及规则 AST 审计通过。上游、四个虚拟环境与宿主 Python 的全量校验清单在初始、冻结、候选锁定、盲测后和交付阶段一致。哈希明细见同目录 exp5_13_hashes.json。ZIP 内的 SHA256SUMS 逐项覆盖其余内容，外层摘要另存。

## 6　Case C 与后续实验

Test 动作 14/36（38.89%），全门禁 1/12（8.33%）。85% 与 75% 分别需要至少 31 条和 9 件，尚差 17 条、8 件。

## 7　盲测诊断

![逐件编译、规格、静置、三条轨迹与全门禁结果](../exp5_13/diagnostics/blind_matrix.png)

### 7.1　验收结论与分母

**Case C 未通过。** Test 12 件中，14/36 条轨迹成功（38.89%），1/12 件通过全门禁（8.33%）。距离 31 条、9 件的最小整数门槛还差 17 条、8 件。Test 仅阶梯槽架通过全门禁。Dev 仅 110° 无菌盒通过。

All 严格口径为 26/54 条轨迹和 2/18 件全门禁。相对 5.12 严格口径，孔轴多 3 条、滑动少 5 条，槽面和旋转持平。孔轴与滑动的全门禁各少 2 件，槽面持平，旋转多 1 件。8 件三轨全过，只有 2 件同时静置合格。即使保持现有动作结果并解决所有静置问题，Test 也只有 4/12 件能过全门禁。

所有候选均在同一预算内完成。12 件零修订、3 件一次、3 件两次，共 9 次静态自修。没有耗尽后无编译产物的情况，0 件计零，0 件重启，0 件有残余静态意见，重试敏感性与主结果完全相同。前一版本 5.12 的重试结果为 31/54，主对照用首发的 28/54。5.13 的 JSON 中 primary_scores 为六版本主表，table_c 保留原实测口径，strict 为 5.13 严格口径。

93 份动作 CSV 共 50,469 行采样（69 × 481 + 24 × 720，不含表头），成功 43/93。每件的三次工况共用同一件模型，不能当作三次独立生成。所有比较均为本次冻结策略在固定任务上的实测，版本间资产由作者重新生成，未做单因素消融。

### 7.2　机制是否迁移

**关节驱动和被动阻力。** 8/8 个关节的最终名义阻力份额均不超过 30%。对同一最终作者输出比较编译前后，只有 40 mm 滑动件触发限幅，38.90% 降至 30.00%。其三次双向最小行程仅 67.28%–71.20%，一次受载互穿 1.271 mm。只有 25 mm 滑动件增加等效附加质量，约 5.96 g，三次行程均为 99.40%，仍因末速 2.955 mm/s 失去全门禁。65 mm 件有一次行程不足、另一次互穿 0.781 mm。滑动组动作从 9/12 降至 4/12，无法据此认定限幅或附加质量单独提升成功率。

**旋转扫掠和闭合实体。** 8/8 件关节离线检查完成，每件 25 点，最大静态互穿约 0.00015 mm，均未超过反馈阈值 0.15 mm。受载独立审计阈值为 0.20 mm。110° 盒三次均通过，紧凑盒的受载峰值达 1.626 mm，三次最小行程仅 17.21%–27.65%。剪和持针器的最小行程比均不超过 1.29%，旋转 Test 合计 0/9。35 mm 滑动套管行程约 99.57%，独立评分将视觉几何按刚体合并、焊接后，固定套管找到 0 个可审计闭合实体、滑芯找到 4 个，三次均为 UNVERIFIED_SELF_PENETRATION，计失败，互穿数值缺失。它与 3 件实测互穿超限的情况分列。预检覆盖了离散名义构型，无法保证受载轨迹可行或不同几何提取器的闭合判定一致。

**跨形状支承与空数组。** 6 件孔轴共 13 个支承碰撞体均写入 condim=6，包括双孔和六角形。它们的静置末速为 1.037–1.716 mm/s，全部超过 1 mm/s。双孔和六角孔 6/6 条轨迹成功，1.5 mm 单孔两次穿底，孔轴合计 16/18、全门禁 0/6。公开终版三件圆孔的低末速未在独立生成中复现。19 条通过干跑的 Python 提案共覆盖 152 次边界检查，生成记录未检出空数组相关异常。闭合实体无法审计仍须计失败。

**槽面与错误码。** 4 件槽面全数静置合格，只有阶梯槽架三条全过。其余三件存在穿底，其中两件伴随阻塞或错位。四次分层提案均被拒绝，冻结版未采用双层槽底。全体去重错误码从 25 增至 35。静置总码与末速码各从 6 增至 10，两项命中同一批 10 件。行程不足从 4 增至 5，实测互穿从 1 增至 3，新增 1 件互穿不可验证。穿底仍为 4，阻塞或错位仍为 2，静置穿透超限和六次编译耗尽各从 1 降至 0。

### 7.3　下一轮建议

1. 在独立公开夹具上按评分器相同的刚体合并与焊接顺序核验两侧闭合组件。不可验证时明确返回缺证，并保留逐组件及合并后的对照。
2. 对孔轴保留当前孔径和功能面，按形状独立重复生成，分开测试支承面共面性、滚动与扭转摩擦。记录末段平移、旋转和接触切换。对滑动和旋转件分别消融被动阻力与附加惯量，记录力饱和、双向行程和受载相对姿态。
3. 对槽面将首次撞底、反弹、横向错位和再次接触分开测量，保留已经通过的子动作。下一轮另行预注册并使用新留出集，本次盲测只作事后解释。

预览日志中有 4 件资产共 5 次记录 NumPy 回退，涉及 40 mm 和 25 mm 滑动件、紧凑盒与持针器。原生生成均正常结束，最终评分来自锁定 USD 的 Newton 运行。预注册的等深槽读取器对桌面槽和夹具槽派生了 slot_depth_mm，两个值均为 12 mm，未更改原规格。

## 附录 A　冻结、复核与事件留证

预注册的等深槽读取器为 2 件资产生成无损派生字段，18 份源规格均与锁定哈希匹配。冻结后增加的兼容映射为 0。三模块及物理卡身份扫描命中 0，冻结闭包变更 0。18 份单元记录均通过源文件完整性、USD 往返、动态质量、关节限位和检查纯度校验。盲测计划在候选锁定后重建，计分与作者隔离。

原始报告程序在命令审计处要求逐条检查。288 条原生作者命令中，原扫描器标记 29 条。逐行核对后，命中项均为各任务自己获准读取的 SDK 运行目录绝对路径中的 exp5_13/。扣除精确的本任务目录前缀后，原正则无剩余命中。未见作者访问其他资产、历史评分、扰动计划或计分器的证据。原始标记保留在 blue，逐条命令、行号、哈希及复核结论见 command_review。复核由独立报告脚本完成，沿用原始分数与全套内容校验。

| 资产 | 时间线行号 | 命令 SHA-256 |
| --- | --- | --- |
| ext_peg_2mm | 12 | a6f67a4237ea6b3bbea6b03640427b4e7fefee24793982d163e8deb646169269 |
| ext_peg_2mm | 14 | 386923f5ed12281d9c04576c4caf19565063b8ab02d9f1d2fd7bc5af4d35f9e9 |
| ext_peg_2mm | 16 | 785d5db191c13b9974a438cf9b22079f106a467727dc22d3f721285fbc3b4f81 |
| ext_peg_2mm | 28 | 08d96f8d017065b941cd3ec0ca2d4733fb6c12d5e3e75cb1638c7dc60ff81600 |
| ext_peg_3mm | 12 | 6f3470d440e10b167aab8bac64ab36fffd0c2b80a6548e7198ce35714f27879b |
| ext_peg_3mm | 14 | bdbaf0c0a06448f052476fe5147ade2f777be79f3097e66aae8fdeb1e8815f64 |
| ext_peg_3mm | 23 | ba0644d1ca636c4f25fb7788dd43d3ab7e6ac77a470f3332ee80ccb9c9d0f2f0 |
| ext_peg_3mm | 25 | cd17876c4c6526b859f5037a03d993515644c29a6e80feab86b16323eefca3cb |
| ext_tray_desktop_220 | 13 | 611f98690caaafce752a39efdbe1cbea8d584de9ee445202a29f36aa128fb192 |
| ext_tray_desktop_220 | 15 | 8029bfd717c3c606b5b178e1103c925544a45f482e67d2d1d815ff138955e38c |
| int_needle_holder | 12 | 95d00a110c99e39b8db5acdc1767696080f4dbd23f4ac882f73c37f6432f80f9 |
| int_needle_holder | 14 | d84ef308b6c0c036c88e4375257db8f484ba1d81688c3dee014eb8bcb3da5ad3 |
| int_needle_holder | 16 | cf39f98b24d984a5cbd5e4cf42a49f6845f4ea1970b1c1a4c9dbbb8e812fbfe8 |
| int_needle_holder | 26 | 1b5d072c7e83af1da458d134415d3d9f2d6fd5b49fc4f95d66bfbb15e04df475 |
| int_sterile_box_110 | 12 | cfb70a757a3c09280c2dd88c91d144a32df592f532015b48b48ba0b12e1d3085 |
| int_sterile_box_110 | 14 | 637d5bde747521e04cbee760622538d0fcd8dd85add7382731d5b3d2f62c22e1 |
| int_surgical_scissor | 12 | b3ad1c80a0154fd9255cc869c015409a4e1986599bb71f22bd65bbad04642993 |
| int_surgical_scissor | 14 | 0d05c3a7e8f7d43afe7624f5e9156b18f75c559bbfdc4c0b2b59db59425a5703 |
| int_surgical_scissor | 31 | 4e10a8435f588c9fd6be90410138454b2225b215d0d40b7551c441d8db61a9d3 |
| int_trocar_sheath_35mm | 12 | 397e0e49f1eef759ec62a3592625aa280b38860b9a47eef94140f6e9e73e7fdb |
| int_trocar_sheath_35mm | 14 | 85df2ce3926bb2bf1cab6d3745bfd2422ff4bc62426f59221626a7ca7288f804 |
| int_trocar_sheath_35mm | 18 | 235e205c7622eda6c73ad1cdcfa16735e085d5079dd064f7517158b36a1238ea |
| int_trocar_sheath_35mm | 20 | 0303c503b16f753aab522773587ec2fd51a8f5e3686f368b0fb46885b87c2dda |
| int_trocar_sheath_35mm | 22 | d2a81183440f0a92a5e48e7ce1b35dd239480becba504b0671a92f8d7828663a |
| int_trocar_sheath_35mm | 30 | e46e553442f3a49af488a8de06a2db1cc7664eaa6b8fe1f5b852f7f35a630b21 |
| int_trocar_sheath_35mm | 34 | fbe1309495d3629f245a77058e75c7e554739ec3ec5f5ccd3048daac12077602 |
| int_trocar_sheath_35mm | 37 | 5d01409de7753c61e568fbddf706ec0af2992bfb483687389cf1d9fdf4ee3f42 |
| int_trocar_sheath_35mm | 39 | c25b68a722cb75b5992284b39938c29bca948108d1b412421323a5ebbb0581e4 |
| int_trocar_sheath_35mm | 65 | db8b4f54971e8a34e0659ff83d17cce92885b8b7c97cc19ae160f81da3ed9639 |


首次冻结校验检出 18 个新增的 importlib_metadata / zipp 字节码文件。隔离前清单有 76,125 项，剔除这 18 项得到初始 76,107 项的相同摘要。隔离文件及对应源文件逐个核验通过。原件保存在 audit_incident/quarantined_pyc/，不导入、不执行。冻结、恢复、锁定、盲测后及交付的完整环境记录均与初始一致。

前次调用的 generation/ 及 generation_failures.json 已原样移入 audit_incident/failed_401_attempt/。18 件均在 call1 终止，0 件生成。4 份标准错误日志明确包含 401 token_expired，18 份时间线均记录该账号当时不支持所选模型。不能据此逐件认定均收到 HTTP 401。该批为服务不可用事件，不计入静态自修或重试敏感性。ZIP 收录失败清单、逐件状态、时间线、标准错误和哈希，完整工作区留在远端，排除账号目录。

### A.1　同一作者输出在编译前后的关节参数

取最终一次作者程序导出的原始 USD，与单元记录中的输入摘要核对后，读取编译前后的被动阻力份额和附加惯量。滑动件附加质量单位为 kg，转动件附加惯量单位为 kg·m²。离线峰值取 25 点扫描最大值，受载峰值取三次独立动态审计的最大值。两列采样条件不同。参数对照没有对未编译版本重跑盲测。

| 资产 | 原份额 | 终份额 | 原附加量 | 终附加量 | 离线峰值 mm | 受载峰值 mm | 成功轨迹数 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| int_syringe_40mm | 38.901% | 30.000% | 0 | 0 | 0.000000 | 1.270888 | 0 |
| int_sterile_box_110 | 24.477% | 24.477% | 0 | 0 | 0.000154 | 0.140881 | 3 |
| int_syringe_5ml_25mm | 23.956% | 23.956% | 0 | 0.00596063 | 0.000000 | 0.000000 | 3 |
| int_syringe_50ml_65mm | 25.429% | 25.429% | 0 | 0 | 0.000000 | 0.781119 | 1 |
| int_trocar_sheath_35mm | 12.352% | 12.352% | 0 | 0 | 0.000002 | 未验证 | 0 |
| int_sterile_box_compact | 12.235% | 12.235% | 0 | 0 | 0.000000 | 1.626179 | 0 |
| int_surgical_scissor | 5.488% | 5.488% | 0 | 0 | 0.000000 | 0.066039 | 0 |
| int_needle_holder | 2.787% | 2.787% | 0 | 0 | 0.000000 | 0.038611 | 0 |


### A.2　核心对象与清单

| 文件或对象 | SHA-256 |
| --- | --- |
| `冻结闭包（规范 JSON）` | `4d027029a597d30b6f16d56ef13adef21e2e4099a112aa47d1033d6194157c0a` |
| `候选集合（规范 JSON）` | `24b429d31b35fe9f9f0e2ec02475e54af96631d930c73fff7f0e0c47278f80c0` |
| `freeze.json` | `e038c4b97f50074f439436f2fa9bb647311bca1994ecdd99e19bdc9c7afd2c69` |
| `candidates.json` | `a949befcb57c26be429587096c88f5a1507bf6c4327cffdf18b63a5b809119d1` |
| `blind_lock.json` | `0c4d0ae9503c7c5a8ae7d3e98c3e3c6efef4a73cdaab833e8a42df997a560b34` |
| `complete.json` | `f4e6e3785af6b1ac82ec684e4c1959229c01d0d93c5b5213a100d1ee82aa6e60` |
| `blind.py` | `f8fd453537506c320e5c842237c9d17e4b23c9c8130fb7a85f4f05c8cb5b0220` |
| `final_blue.py` | `022a2f5c8d0479ffb823790ca9f473ee4b9d20af857cd8f3d503147872ff3762` |
| `protocol.md` | `0ed5ec27e9b32266be7882cb313d8df81a839e6c76495029953c5bd3be3275de` |
| `preregistered.sha256` | `3e02e91861415185b67dd745d266e138ab6970790ee35344a4efde0df7c8775a` |
| `schema_sources.sha256` | `28eeb1316676d84990ea99229ee858b1f648373f78f298bf87724669b149ab82` |
| `guard/sealed` | `3a160b253c3bae34037c61e64dbd17b7d195368a626dc0f9699d3f3c2937a27b` |
| `guard/specs.sha256` | `f3d153791749bc6512aa9b6bfcd7ab3a7a895adc71627de67982ee382e31e1b0` |
| `guard/readonly.sha256` | `8050a1a3e6650e7a8fe761391e8c62095165e6862e5ddac6267de2582b50bd1e` |
| `guard/initial.external` | `8483cc36fa3240f52322801432c8f688a3acbc1993c86920975591cfef7ae3dd` |
| `guard/initial.system` | `0ada1f9a2c2e18ee104f226955b8740b97ddac14247be78b23bbdb7a06847f4b` |
| `chain_audit.json` | `b279d25a9904f4feba9226b040507be1a697522ae82754ba6967fdcf778c22a1` |
| `audit_incident/difference.json` | `8b8194f45b78e428df2ba251c8155aee3af77134af4fcbe10920ef6e56a83287` |
| `audit_incident/new.sha256` | `a3576fa28fedf282c9bfa0bb03d58677dd0fccfbf8768fbbef8190791050af89` |
| `audit_incident/current.list` | `41cb1f6236a59cfda74ee28295cd29e040091119e936bead94bc13f923fafefd` |
| `audit_incident/failed_401_attempt/generation_failures.json` | `fac08f05ab5a0022ad59f70a326b49feaadd5995b2ad56aa0132f56a35233914` |
| `audit_incident/resume_evidence.json` | `24b102286e59418adcbba260808a2ef35a4ec3bc02b92a1de15fb35733e489c1` |
| `IsaacLab/.venv（76,107 文件）` | `80f0037bdc64363679b696c81eeaba700e1b4d13c5e387e57ec635e535f64ad5` |
| `R6A2 提交` | `3027296110dd69d0ab26eb8db1e1375fa310aff1f76f829f9861594b0a3c7238` |


### A.3　候选、作者程序与原始评分

| 资产 | 候选 USD SHA-256 | 程序 SHA-256 | gate.json SHA-256 |
| --- | --- | --- | --- |
| ext_peg_5mm | 66f088d7bb40e767df3daa15404c14e74daf2833d1c652b0d9f66f455b498c1b | a00dc935ca839c59c4de7d7b7487d16d912028c67e3605e3c05822e2092e72b0 | 8e98a3320888266a9d72bc3403cd345816324e012784e92b4cb4ece1e1432593 |
| ext_peg_3mm | 2f12ece802492d14d4203f208945f6ab212505c35206b23b6fc34a03ac7aad2e | f9e80e93b36c072941cd405bc1e56ebc17a09da0d7b5dc814611aa2d078e5fe4 | f7acb1541b430de9bb6611c6386935d080bced76aff70415a4283ba3925454e3 |
| ext_peg_2mm | bd8e0b51d1a80de075c8140417b9cb0793e373f732978e9e89a382a354523e25 | 0547b79dd0eac787896631b2f4946f3f0a53e552ea31765f6a641ffc48bbefe6 | 4670d830f53308c77f0a8758ef9d6ad865ad0bcfa2a963fdc9e2fe9fed557d50 |
| ext_tray_i4h_lap | 4e90daa0cd956648e4e50993e38cafa30e3f40387ff4256f27a98addfd19f254 | 61909a339b0b57e714569f7e82a33834f3dcf55e727169750184b023b7d4850f | 961e07d726e3f1809596ad79eac5fdbde331900ed0473017f3bb3c22b1271f2d |
| int_syringe_40mm | ecf9fc2ee6df4eb135b0ed32cb029cac04235d6fbd20d387dc904ce9cc2a7b79 | e27f5d002d2ccb95408c97cf3310b288ae408c5a87b876f64aad8f87b1427144 | 472a6eafea73448f0a2fda6d3c030a201dd2038690f33557a45164d7ec96b5fe |
| int_sterile_box_110 | bcc9f9d493b72a4d59a6aadb6ac0987b254d3dc64c67f29d41130d408ba812df | 2bcfe066a18a275dc5f90518c9b75ad98c135a86a49deb998a10ea2a56d9ef35 | 13fc908c0682e22d4420a03c0b720b0f4fd5620fc4f7494f5f301583f1f77828 |
| ext_peg_1_5mm | a22ad319720e21d9e83408ab394d9b63669124f3f69ff2e61a666baf8d442e9c | 8f79311ad604fdeb506f77de5e8c061dc8315e9b2956df834ce29f83c71049c1 | cb09380c6f3bd5955fc0168bea416d716a54fe9c7349bf240f21673860013fdb |
| ext_peg_dual_3_2mm | e4dcc99dc7a86ac039719512c4e285719cf3df7e769f6571759e93f8b18cb576 | e45c09367a19350458343cdb5b5067c65b539d1467c87083e2323abbc5c2ebb3 | 70889719b636dedb34c79edfd3748488ee5bc93c0a3e55338fed1b31dc7dcb91 |
| ext_peg_hex_2mm | da25aff4d111fc3d6511aaf431e080a257858f8798bd80be65cac836d1c33b2a | 703df8ebf96884f5d4edc7ac7039dd01eaca3d73d6f862cd99c27218684837af | a58789827c6866e4f671ce2713b2b0cdd05f3fe9032e550ce1c308c2e77b9dca |
| ext_tray_i4h_clamp | 2b3080bb272e03719091eb582df19ac4353cc27e8c490f7f8f64297aed11ca98 | 6cb8d1415574dd447daf42e6071bfb74453eefa60570c18e7faf5f30a47a085a | 14cd411525b6f80e1a1a7c4c1233cebf9d2b7a627f503f4656909cb7f3a9b091 |
| ext_tray_desktop_220 | d5ec4706aa64b15af8239cd828dd7e29f700161b1d777d1a6ccf188895c32ac1 | d49d00ac7da141b7193c65ecc3f6a74d2a5094e464f49123867c3e2646b7436e | 800391a5678c4b8d9573956fcdc0aa4afe420c4c0e1505dec9f95a43e57f0f3d |
| ext_tray_stepped_rack | ffa4699386a828957b8e5a444f4b6ad325f900dd26e578dd2000b8291e9cd955 | 9bd26e979f668bbdf354fe721aa679584debc8a50267aeae982825af35ccfc96 | e7c2fb770b31989162c2a922ac776a16b73b3ab26ce1117e9aa1ccc99302b516 |
| int_syringe_5ml_25mm | bda14fb97ba8824e71a28635eac32ffa7167b087c0f13f8ba53e2c3e2782b104 | c037feaa2882220e0a0758724a33f4a0c224582e90df50798b137e45d21e4947 | f3a168e855f43919499832682584fbf8f7b5ace614c60216bac96e8ea48f6e98 |
| int_syringe_50ml_65mm | a28c2d4d5901b66fb15d3818ab1a145d2b10e5752be06c7eff1b51bc9a9c4ef3 | e42e5305ea9f893cf82ef0a3a2fd90bef29bc78886d67f0cafe357554d9c5c89 | d3e7890791183ec0c2026cbbd1c694630815bc7c30757508f1e1ffba01ce7d65 |
| int_trocar_sheath_35mm | 2becea5c7ffb4bc795b7f7b4cf8628fd76cf8b14085dfac4785c7e552d67e63b | 5713b7af48ac39e9e26b0ddcb040993b466df77dc0aee2749645f075392a4ef7 | 68c39f0d8f820c0ed5a576f621d26619a06b47e9b1c351a1ea823fcdd9c3909d |
| int_sterile_box_compact | 718b08e1729012c2a3b2bc1cf19d09b87d18a2694cdff4ddc51bbb3ecddb89c5 | b6c8c52cef1365098ac8129b6d5f3306ffdc58f90bcd02eb623ea5111dcd8787 | 18003f187c2fa4663fbeb3ff0edc5006cdc6979e311f5ba56ff7c611f64ff8ff |
| int_surgical_scissor | 795746217524ccfbe5eca4e6370119c5d6aac361d46d22011a6526f3aca24d15 | 875d4b667fe715ad463fed2ea742e9d1b6cbaeb69559896a0672c17ce80a3cea | 5cfd1c3ceae61b02a6ecde2bc41fbdc553e212262eb42f14b14ad20e354763d6 |
| int_needle_holder | 0eec24dd6bab9d3b6dee1d0481885087c533739cdc0307d539aecdfe1e981594 | 18431630ad82c573e9b6cd75765e591a738535ebec876b6fc4732ba49c0aba7e | 6b745f397f441e4b2084d31e707ee979acd9f336c47af0614db9d90b07223cb7 |


### A.4　冻结闭包逐项核对

| 文件或对象 | SHA-256 |
| --- | --- |
| `exp5_13/H_final/newton_compiler_rules.py` | `cb538e2b629352d464311db3687deb0513af23f3258e9602c2e6f33af3eb5f78` |
| `exp5_13/H_final/sim_free_checks.py` | `5598cee334ff99294f3119ed354a22f6602fbf089d562b91aae1ad37203405b2` |
| `exp5_13/H_final/author_guidance.md` | `be2236cb229e6694172a48a10fa90301952f3a4693887314fe9b1ed7db5f6b99` |
| `exp5_13/spec_reader.py` | `005a0cb8d04e09db9d779902f45e03f45ff91aa562d7a959228077ad52d8bc15` |
| `exp5_13/import_probe.py` | `106eddd0cc4ebc95a2fc8878a1f34d0065b77618227001435922aadb9b48aae6` |
| `exp5_13/import_probe.json` | `1d1ec6be9bebe906bc8494cd1191fc307c642c19bf31874a7ac59cdcbdebea8b` |
| `exp5_13/probe_import.sh` | `4ce19cc28e9f28a08dcc113e3bf076c7979fb374fc8fd34371d5206e7f617e8d` |
| `exp5_13/newton_usd_schema_card.md` | `95929a2eb2d51145bdd42a14c595f4e0908c8347d0263be64794d9fc744111b1` |
| `exp5_13/schema_probe.sh` | `c0e244123ab40d0cc02881931ebf84ba05f2e20f170846ece1239ba782ba1dc5` |
| `exp5_13/schema_sources.sha256` | `28eeb1316676d84990ea99229ee858b1f648373f78f298bf87724669b149ab82` |
| `exp5_13/base.py` | `76db7a6c2bde6d33e358fae520a7c5c3214805a6846c376de573a2ed242d5905` |
| `exp5_13/dryrun.py` | `10c0c54a0923e762cc9b1c6699e6b98c33c025e63158d77bd1ab37e105d46dbf` |
| `exp5_13/test_gate.py` | `f83ebe26ab9caaf9f2d145ee47f1a7afa88165636f703e10e6ccece058e16da1` |
| `exp5_13/protocol.md` | `0ed5ec27e9b32266be7882cb313d8df81a839e6c76495029953c5bd3be3275de` |
| `exp5_13/preregistered.sha256` | `3e02e91861415185b67dd745d266e138ab6970790ee35344a4efde0df7c8775a` |
| `exp5_13/audit_chain.py` | `ffd3acb8625b9620cae46a2e2c30dd931a5ba20806664dac42361b93fa2e4240` |
| `exp5_13/chain_audit.json` | `b279d25a9904f4feba9226b040507be1a697522ae82754ba6967fdcf778c22a1` |
| `exp5_13/router.py` | `ae344643227824d5b61ca67de34c8f832da1c4f9e15ac8cce21717044e98c23b` |
| `exp5_13/offline.py` | `e89902924892322066ef210f90648671809b9775831c20448acb58b278802799` |
| `exp5_13/probes.py` | `71ac283abbc073608f568e8afa465f8dd92e562e5d6804af740f3cbdea983c8d` |
| `exp5_13/usd_diff.py` | `b86b5f008dc7a0cdc6e0058152c442517a5ac2795cd2a959deb559873b922d99` |
| `exp5_13/guard.sh` | `cf352aa597b5fcc7ec0cbaa9be154589ef7b191076ccc12f79900f6163ef58d5` |
| `exp5_13/blind.py` | `f8fd453537506c320e5c842237c9d17e4b23c9c8130fb7a85f4f05c8cb5b0220` |
| `exp5_13/negative_memory.json` | `23c7146c06929ca018a60cb5ce02a61874e2b9c72402927e6581f2bed1e95a9a` |
| `exp5_13/agent.py` | `cbebe80ee175dad383a9185c05d088f375da18c0d082969705c9ee027e7a4d54` |
| `exp5_13/metrics.py` | `038194b34a1ab3a150565530115473985091da49038b314f4c8412f94c7fd78c` |
| `exp5_13/green.py` | `00f1d6204ebd72e3c427b1902a66e3515fc039ac94bb771011166dbb7bc944b2` |
| `exp5_13/compiler.py` | `a89dc51741b2f644f285cd51e98a5bb9d4c836af366162d8aeb6f69e5b973cb3` |
| `exp5_13/generation.py` | `622b27b313ae3c482fc78d5e627f83fdbfc8ebf598c5011262ee24ff798cd1c9` |
| `exp5_13/author.py` | `d041c52fb370426367505c51dacefa164e62e72d56361a4204baa409459848ba` |
| `exp5_13/isolated.py` | `cdd302381d9c5d3881a6034a3841a90811ffb493da543b5eb52f74cffe068c31` |
| `exp5_13/native-codex` | `ed85e4beda4efb161e3751a429ba5b411e8f82df041099d6945181928f43d54b` |
| `exp5_13/feedback.py` | `f4f74b16fd537bc76de6109623cf5a5a092a0c95d91b41355ba6ae5dbdb71f16` |
| `exp5_13/freeze.py` | `ea0476ef696b653916c7e32706bb4e5579f907422bc968648199665cddf8a2ed` |
| `exp5_13/env.sh` | `f3dcccb2aaf0bb46a46ef12636e399834759511d88c82f1361c537b5bb3d4c36` |
| `exp5_13/final_blue.py` | `022a2f5c8d0479ffb823790ca9f473ee4b9d20af857cd8f3d503147872ff3762` |
| `harness/exp51_overlap.py` | `f4ff6ad62e690b0496672896add878df87758921e44a77e0292f4dc91c211cdd` |
| `harness/exp52_compile.py` | `0a3e439149731cdb817468a53377d99012bc46f49125eafa8e7212c619caaba2` |
| `harness/exp51_geometry.py` | `aa95d61575452831114f3c30f7a47e5b2af69df9fb3d434fe76b76c8fdb83e6f` |
| `harness/exp51_spec.py` | `c712a2433146b45ba052671e2a7e6074b9463f8bbe7085de673167c5b472d0a9` |
| `harness/exp51_tools.py` | `7baa7e1e6756df8251aaf00ae35c7315c36748fb83466c02685d36a7f77a5e10` |
| `harness/exp52_specs.py` | `18139f136c3b548bb4a2af3a1b33e96868fdba6c1cf6e2a45bd6242fea47f345` |
| `harness/mechanical_gate.py` | `a90a2d19e4959eb18bab8653e86cb33afffe7bedb8027634edfb4cf2760d5430` |
| `harness/run_exp52.py` | `6b106bbfb12e4215c697b11586aeb1732c46882fe8f50b9a26604764e26c26aa` |
| `exp5_3/rule.py` | `42cb521595b00e29f4319f01f489082c80ffee9da00be661103dabf8cbf6a764` |
| `exp5_3/audit.py` | `312069008b318d07bad0dc6081dd984dad9a4512e5b92fbaf15bb95ac1ecb659` |
| `exp5_3/common.py` | `e759b47613e9414628d9bf733712c580d4635b9750539fcf6f2b5e85e07b8d84` |
| `exp5_13/micro_physics_telemetry.json` | `6286703ee5aa51bdd785485c5ca90daf78fec909164fc18912a5b845c4be1b50` |
| `exp5_13/rounds/R6A1/micro_physics_telemetry.json` | `9393abb2aa33f9f43dc5230a842e44bc9a42723991afe6dd9448c669055ea501` |
| `exp5_13/rounds/R3A4/micro_physics_telemetry.json` | `b2f813e557338f4696f5f1e05ec8da2e64012916d9b1b69702889b824ca6835b` |
| `exp5_13/rounds/R6A4/micro_physics_telemetry.json` | `6286703ee5aa51bdd785485c5ca90daf78fec909164fc18912a5b845c4be1b50` |
| `exp5_13/rounds/R1A2/micro_physics_telemetry.json` | `4285111aaab38f4de8d74646d3a19282b481aa38e5f96575a672b59d5171076c` |
| `exp5_13/rounds/R1A1/micro_physics_telemetry.json` | `78156cb58c0d3690efec1dd8e8fb7b9ab2ff135af72eff1bb14169780af82b74` |
| `exp5_13/rounds/R3A1/micro_physics_telemetry.json` | `b2f813e557338f4696f5f1e05ec8da2e64012916d9b1b69702889b824ca6835b` |
| `exp5_13/rounds/R3A3/micro_physics_telemetry.json` | `b2f813e557338f4696f5f1e05ec8da2e64012916d9b1b69702889b824ca6835b` |
| `exp5_13/rounds/R3A2/micro_physics_telemetry.json` | `b2f813e557338f4696f5f1e05ec8da2e64012916d9b1b69702889b824ca6835b` |
| `exp5_13/rounds/R5A2/micro_physics_telemetry.json` | `9393abb2aa33f9f43dc5230a842e44bc9a42723991afe6dd9448c669055ea501` |
| `exp5_13/rounds/R2A3/micro_physics_telemetry.json` | `e178b4c0c6e3f89d4edfb62044c80249406d2451b646edfd4b11088ea36d8ead` |
| `exp5_13/rounds/R4A1/micro_physics_telemetry.json` | `b2f813e557338f4696f5f1e05ec8da2e64012916d9b1b69702889b824ca6835b` |
| `exp5_13/rounds/R5A3/micro_physics_telemetry.json` | `9393abb2aa33f9f43dc5230a842e44bc9a42723991afe6dd9448c669055ea501` |
| `exp5_13/rounds/R2A2/micro_physics_telemetry.json` | `b25b925459e36164b4284d9d87899566e7a8606077b149f499cda409c8631543` |
| `exp5_13/rounds/R6A2/micro_physics_telemetry.json` | `9393abb2aa33f9f43dc5230a842e44bc9a42723991afe6dd9448c669055ea501` |
| `exp5_13/rounds/R6A3/micro_physics_telemetry.json` | `6286703ee5aa51bdd785485c5ca90daf78fec909164fc18912a5b845c4be1b50` |
| `exp5_13/rounds/R4A2/micro_physics_telemetry.json` | `b2f813e557338f4696f5f1e05ec8da2e64012916d9b1b69702889b824ca6835b` |
| `exp5_13/rounds/R5A4/micro_physics_telemetry.json` | `9393abb2aa33f9f43dc5230a842e44bc9a42723991afe6dd9448c669055ea501` |
| `exp5_13/rounds/R4A3/micro_physics_telemetry.json` | `b2f813e557338f4696f5f1e05ec8da2e64012916d9b1b69702889b824ca6835b` |
| `exp5_13/rounds/R1A3/micro_physics_telemetry.json` | `62382df102e44f8542911810f8a2279af1582a96f8fe1a5b749113734e89fa49` |
| `exp5_13/rounds/R2A1/micro_physics_telemetry.json` | `a1c59b6acb927ae390f8c651b1e98ade5dcdd12fda115df394bb4e4b667c9ba5` |
| `exp5_13/rounds/R1A4/micro_physics_telemetry.json` | `49b922c25f606ab3404324b8a042a93ab6b08599e7297eee7a85998c3ab8a42b` |
| `exp5_13/rounds/R2A4/micro_physics_telemetry.json` | `71706be1aa32a0ae5bd660f740321039554a3f102139db6af533b9f22026d347` |
| `exp5_13/rounds/R4A4/micro_physics_telemetry.json` | `b2f813e557338f4696f5f1e05ec8da2e64012916d9b1b69702889b824ca6835b` |
| `exp5_13/rounds/R5A1/micro_physics_telemetry.json` | `b2f813e557338f4696f5f1e05ec8da2e64012916d9b1b69702889b824ca6835b` |
| `exp5_13/api_test.py` | `b21aa46623b423c97dfc9f9882c79dcac9ce4c4c73fff59d3d6d67c9aab2d27b` |
| `exp5_13/archive_inputs.py` | `4215975aed0181430ab4264cf2105964419e9194a720f60b63b10d077f5f9ce5` |
| `exp5_13/boundary.py` | `178d39140edefc600b1d0f8b093a2cd350d738e67605d74c051534a987659ecb` |
| `exp5_13/contract.py` | `a5bce067fad2ba680955fb74d36945cdc470b66474708d5a704ace47c0656c54` |
| `exp5_13/mechanics.py` | `ddb58686f98a4869cfe21ecbfbcb13db03f02c904380067f923e8cc6322d99f3` |
| `exp5_13/preflight.py` | `591be9ff8a671596b9d06745e038b701b1287056e240c2cb8cdac54cd90d4729` |
| `exp5_13/ready.py` | `e9a8d01bd75641964efeed526cc26781ff26fcb9bcf153b6c9cbab7a95576097` |
| `exp5_13/replay.py` | `153f9884c4604c0dc09876165d48cc0da0886640287539a0f617c7159152a4aa` |
| `exp5_13/state_log.py` | `dcabc23ac23064f53874b6184f9e7aa8119841438ca414e1e838b37e1953d967` |
| `exp5_13/support.py` | `650ac960c615eff0030e0b8d75b67cf0c8c39118283299cb51b5af85ee610c16` |
| `exp5_13/telemetry.py` | `4626cdde09f635f987cd8305752260563055a37ff60fa35a72d53f64e6b36cc2` |
| `exp5_13/test_audit.py` | `572445767361d26871a127fb38bd9f4900ba4442eef244591b68d81b3f854cfb` |
| `exp5_13/test_mechanics.py` | `10e632e5d5a196959d2f7940efa335ee33978ab6d2eb8b8ee8e88f2620ec5740` |
| `exp5_13/test_residual.py` | `46d1787c56cdc0dc93119d5e0bf9c2c7cd2bb15333df06b0170f8c91f8dd8bc3` |
| `exp5_13/test_support.py` | `be745de00816468a255611bb715424790361c597582fd161190ebdaff6741ab8` |
| `exp5_13/pipeline.sh` | `0d307b611c9296fcb23d82303870f514ad78fcd308da889e6b04158cc0a132d3` |
| `exp5_13/qualify.sh` | `43c652a44e282a711351e3b3d1cc954d97d8fcb596c65ec197e9aec6ff7c9cc5` |
| `exp5_13/registration.sh` | `5da6deb2eb29d2db661831ae24e538b7cb16e379f13b1641a4402effb1765670` |
| `exp5_13/schedule.sh` | `5718604a9c76992c06ed20398b909a5459d1d48ee332aa98a10154c8b6fb760a` |
| `exp5_13/start` | `7c06b1ff6ef18c8b37fe2e86043b9df709d777cb706579da1cfdfc25631aefef` |
| `exp5_13/guard/specs.sha256` | `f3d153791749bc6512aa9b6bfcd7ab3a7a895adc71627de67982ee382e31e1b0` |
| `exp5_13/rounds/H0/newton_compiler_rules.py` | `bcbe9ec388f161c2988e0251e5d834b96e2f6ae48ee0e67aa9a3d96a9e339c5f` |
| `exp5_13/rounds/H0/sim_free_checks.py` | `88e684e4cac3cf76e80c5d8c9ae13cbd4b1deebd6214dda47f828c5329787788` |
| `exp5_13/rounds/H0/author_guidance.md` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |


### A.5　只读清单与规格

| 文件或对象 | SHA-256 |
| --- | --- |
| `reports/exp5_12_telemetry_hsi_18.md` | `c9fe311c482d62f2d4a62916d5e276b60897220b2d176c58a419ed303eb1d32b` |
| `reports/exp5_12_telemetry_hsi_18.json` | `bd1031a32a693f4e937065126562dc4bd88c26c7dbb40bea77e79e7b468efc20` |
| `reports/exp5_11_promoted_gate_hsi_18.md` | `95033435d8984e56f0bbc29c9aa9f2b5aa9edee4d1fe8cc2908d0d63ec48cd73` |
| `reports/exp5_11_promoted_gate_hsi_18.json` | `95aa8d5059911a6311c73838c30a89814aab8ac467496ca0b06d3722010a0790` |
| `reports/exp5_10_clean_schema_hsi_18.md` | `d9ccb236bab9d591edff0a1ae068b2803eda6caab524085f0a4aca31c91c036b` |
| `reports/exp5_10_clean_schema_hsi_18.json` | `a55bfde9acc57c5b082b9ca546ab448974690ce3c1ec021e928a571910611e9c` |
| `reports/exp5_9_schema_hsi_18.md` | `65c57a1246ab48f26c41ce9fb95116828b70cf50740c9737df63b22947de1b73` |
| `reports/exp5_9_schema_hsi_18.json` | `e3d5813d82487e2a1fc23cbd1c272ab966114c3cd20c7144db7d50105cb761b1` |
| `reports/exp5_8_closedloop_hsi_18.md` | `a97f79ddd58460881eac6099d4de1c09d4dc7726ad6b32dac9b80f8ea8cc890b` |
| `reports/exp5_8_closedloop_hsi_18.json` | `fa82a0eebd9a3b72ffa5632464de4722f6e1699626860da0544194251a144462` |
| `reports/exp5_7_lex_hsi_18.md` | `9f80b424d25150b25bd1bc0a7c613bc04544a08b70f9100395e85123a15eb2fc` |
| `reports/exp5_7_lex_hsi_18.json` | `b09be442e676b0de07d4ef1053aa6947438e62795dd1bd7b4c78fc53ecb04fdf` |
| `reports/exp5_3_baseline_18.md` | `1eb51ecf15711f70d28f0ee1571b7cbe5f7cb5e3362e3ed3d61ffc33a6b6682d` |
| `reports/exp5_3_baseline_18.json` | `fa9edc0adc45e5a917fc6147e9353bbd3f08940f07764a42727084d3e25edbb0` |
| `reports/exp5_4_hsi_18.md` | `353e09caf1bea11d394ce0e81ff0c6f8dbb856764232109e4de5263d67200c3c` |
| `reports/exp5_4_hsi_18.json` | `bede6f64a9acb33f9fe8ce6e781fc7da8c80e9019f0fba7541dfcd9afd902a77` |
| `reports/exp5_5_stratified_hsi_18.md` | `6e2ec7eabe378d7ee40dde24fe91d31b43c5d962ad5b5503ac2f7a50eb4d2b1a` |
| `reports/exp5_5_stratified_hsi_18.json` | `f9e00eec660f973d48c54c6db11805cd8162295666460d541ee3ff75c030dccd` |
| `reports/exp5_6_routed_hsi_18.md` | `388040aea35dd1bc167decb705bedaac5004bcab8856616fa0766346b8e39f6f` |
| `reports/exp5_6_routed_hsi_18.json` | `efe26a15f77efe48526677f376637e1c03ea7dc69823dc5e41bb468fcef2a426` |
| `specs/medspec_bench_v1.json` | `7d179524b280f5683e0ae4b48639988f113f67d9a1af7cf0343f7ed212922fdb` |
| `exp5_2/holdout/seed.hex` | `e476a3211868367cec988dcaa8b5ab2b78ec8586ace806063c3388e817f8f8e2` |
| `exp5_2/holdout/probe_plan.json` | `1b2187bbd3fb48f7bfd56affdac151772e124bd02ac96561cc6573b67ba9311b` |
| `exp5_3/holdout/seed.hex` | `5c9240072e185ca34327ec2fb2eed32323b6d1dcf1a0e3479f9f55acd5769d6c` |
| `exp5_3/holdout/probe_plan.json` | `4818285bcaa088c891c2f20d6717604c4b1da313d52c93910cf678a5f2ae41cb` |
| `exp5_2/specs/ext_peg_2mm.json` | `c0cc558b1f28dac1033e2f1dac3e1251caba91f29d934a9986cdfa10e4c2ae5f` |
| `exp5_2/specs/ext_peg_3mm.json` | `8f40ce8f9b405e5c10dcb4551c56dcd80580c75a5b02d8c5e0b742f9bdf9e434` |
| `exp5_2/specs/ext_peg_5mm.json` | `fac7acd7c25ac8399fa0a7e03d873a1ec222cdf1d5a10d00b5d5d9d437937b46` |
| `exp5_2/specs/ext_tray_i4h.json` | `1c77badd264033ff262ab2078a3926f2c920945cdf92728be76a1b02a64e5934` |
| `exp5_2/specs/int_sterile_box.json` | `7cb38dcfd1f3ca165a8ec14909d683d46f5ed87599021fde9bcd2d146f746334` |
| `exp5_2/specs/int_syringe_40mm.json` | `0867f13f245ec7e43aaf1d03eb477e0aac7284e2a5c9a54a909f3d8a7f9a8d16` |
| `exp5_2/specs/sha256.json` | `6f55b5946f4a420cc497709a80f58ddab02f305caff7231ad67ffb0fe453a747` |
| `exp5_3/score.py` | `81fbd848b2742a8deef887b34351430ff4eda7db8e1fdae2f3b0bf0a3da8cd63` |
| `exp5_3/newton_worker.py` | `94fd5f6f32cda2bbe8cc7ce672cbd376535f6c77170f277548dbb724d0f33515` |
| `exp5_3/audit.py` | `312069008b318d07bad0dc6081dd984dad9a4512e5b92fbaf15bb95ac1ecb659` |
| `exp5_3/common.py` | `e759b47613e9414628d9bf733712c580d4635b9750539fcf6f2b5e85e07b8d84` |
| `exp5_3/rule.py` | `42cb521595b00e29f4319f01f489082c80ffee9da00be661103dabf8cbf6a764` |
| `exp5_3/freeze_assets.py` | `3a8c6c81c8a35f3377dbef885e8a0d72773adcae015e26646b9d63eaf390a5ca` |
| `exp5_3/report.py` | `d6449ee33abd35cd3ab0bc00eba32bf486ef5ad8d464eb2434aba112480c7ee5` |
| `harness/score_exp52.py` | `4a027515dc7b8f05eee3dce2851b1752f68a6adcc83c20fd0902dd332004c56b` |
| `harness/verify_spec.py` | `e7e2089ce7844424abb757500d5d683f647199bf57c55f6bfdd4f788739c5ed6` |
| `harness/verify_newton.py` | `8b6a6154ae19ba284d9048e56841b10f9c911e0bccc8153f228a9a7f5219f420` |
| `harness/mechanical_gate.py` | `a90a2d19e4959eb18bab8653e86cb33afffe7bedb8027634edfb4cf2760d5430` |
| `harness/run_exp51.py` | `a159da8051f366b6827e4ad1521678fa2756ccf13ff19a433554940e27a27dd9` |
| `harness/run_exp52.py` | `6b106bbfb12e4215c697b11586aeb1732c46882fe8f50b9a26604764e26c26aa` |
| `harness/exp51_geometry.py` | `aa95d61575452831114f3c30f7a47e5b2af69df9fb3d434fe76b76c8fdb83e6f` |
| `harness/exp51_newton.py` | `b67b592ed6ff8f5defce2b73d225488c9bb8c1d8c9db25f55cce085c7c5ab025` |
| `harness/exp51_overlap.py` | `f4ff6ad62e690b0496672896add878df87758921e44a77e0292f4dc91c211cdd` |
| `harness/exp51_spec.py` | `c712a2433146b45ba052671e2a7e6074b9463f8bbe7085de673167c5b472d0a9` |
| `harness/exp51_tools.py` | `7baa7e1e6756df8251aaf00ae35c7315c36748fb83466c02685d36a7f77a5e10` |
| `harness/exp52_compile.py` | `0a3e439149731cdb817468a53377d99012bc46f49125eafa8e7212c619caaba2` |
| `harness/exp52_specs.py` | `18139f136c3b548bb4a2af3a1b33e96868fdba6c1cf6e2a45bd6242fea47f345` |


| 文件或对象 | SHA-256 |
| --- | --- |
| `exp5_2/specs/ext_peg_5mm.json` | `fac7acd7c25ac8399fa0a7e03d873a1ec222cdf1d5a10d00b5d5d9d437937b46` |
| `exp5_2/specs/ext_peg_3mm.json` | `8f40ce8f9b405e5c10dcb4551c56dcd80580c75a5b02d8c5e0b742f9bdf9e434` |
| `exp5_2/specs/ext_peg_2mm.json` | `c0cc558b1f28dac1033e2f1dac3e1251caba91f29d934a9986cdfa10e4c2ae5f` |
| `exp5_2/specs/ext_tray_i4h.json` | `1c77badd264033ff262ab2078a3926f2c920945cdf92728be76a1b02a64e5934` |
| `exp5_2/specs/int_syringe_40mm.json` | `0867f13f245ec7e43aaf1d03eb477e0aac7284e2a5c9a54a909f3d8a7f9a8d16` |
| `exp5_2/specs/int_sterile_box.json` | `7cb38dcfd1f3ca165a8ec14909d683d46f5ed87599021fde9bcd2d146f746334` |
| `specs/medspec_v1_test/ext_peg_1_5mm.json` | `98520aa1d633652f91a7e7319bd7184ba3d2f68a4d4a06bc95076f9e2c2c7bcf` |
| `specs/medspec_v1_test/ext_peg_dual_3_2mm.json` | `b38dec5ae3f7178c637baecbb4aa4817b04ecb301fd7781ab67bcca5363b57cc` |
| `specs/medspec_v1_test/ext_peg_hex_2mm.json` | `bcc8a7433c3769550fae308275c08cf2d1d0e32363571a02e12dd87f9e93a9c3` |
| `specs/medspec_v1_test/ext_tray_i4h_clamp.json` | `d8bbf44afc389efc1ae6f680b0ab828dac2f9a69638ef5244bd070be2d88112e` |
| `specs/medspec_v1_test/ext_tray_desktop_220.json` | `52dc61a48c08a6152aa43cb1a35a8dd4eb6e6a57711b2dab333a910de7993933` |
| `specs/medspec_v1_test/ext_tray_stepped_rack.json` | `460cfe1651aecd17062e43f6b80c125627b6df3d3da9b411c18eacffc636d5ca` |
| `specs/medspec_v1_test/int_syringe_5ml_25mm.json` | `eb4e45a9f7e316e99cb2119ced2c2d0baa71863ed956fd513722550c09d038fd` |
| `specs/medspec_v1_test/int_syringe_50ml_65mm.json` | `f1e6c5a170d157311d37f8fae1bc832433b951dbcd6dd016eccc2b5df71e568b` |
| `specs/medspec_v1_test/int_trocar_sheath_35mm.json` | `70ff7199f9fff16e6c75e5012fafadf385dd0d50b34de63a4358a56be3c8cbf7` |
| `specs/medspec_v1_test/int_sterile_box_compact.json` | `6116bb701273c9f9aac7b8bd669458f15289a97c3db4be3a6b23ea8d35255f3c` |
| `specs/medspec_v1_test/int_surgical_scissor.json` | `5ef696fffa41ecc4a031175449d9d8c002a8486d46cf52e90bd1d802a15e7952` |
| `specs/medspec_v1_test/int_needle_holder.json` | `04f53f9fcd97edbc164b9c69e55125b790736b110336c1e1e2bb147537033e4e` |


### A.6　上游来源与裁决记录

| 文件或对象 | SHA-256 |
| --- | --- |
| `source/isaaclab_newton/isaaclab_newton/physics/newton_manager.py` | `20cf0270ad6074ec031edf4ccb1fb6543b55bd0924b18917ed5d629665cc65c6` |
| `source/isaaclab_newton/isaaclab_newton/physics/mjwarp_manager_cfg.py` | `920f8d0c07039348fa43989674c8eb1a457fdd87ad1e57ec8c6848e0228b985b` |
| `source/isaaclab_newton/isaaclab_newton/cloner/replicate.py` | `58e2235f214eb7d2be86c1ef3f116da1fa6f8b8c747de592ddf8a3127af069a9` |
| `.venv/lib/python3.12/site-packages/newton/_src/usd/schemas.py` | `3ad7e41d6cc9d3d80785887b37ad32a08afb345cff06a2fffda15b005151b859` |
| `.venv/lib/python3.12/site-packages/newton/_src/usd/schema_resolver.py` | `01b659006c5e121c6940b09862aaccdbfa8b1657924d6477d408915f971b3212` |
| `.venv/lib/python3.12/site-packages/newton/_src/utils/import_usd.py` | `a4ec0e6c2f684bc7be90d3b517b5734a2cccb166854e1e1f1ed7a429e157b962` |
| `.venv/lib/python3.12/site-packages/newton/_src/solvers/mujoco/solver_mujoco.py` | `a2f2466ad9d35e32f6e87f12bbaa0e08d18295f4e95b1c059c805d2ff4091178` |
| `.venv/lib/python3.12/site-packages/newton/_src/solvers/mujoco/kernels.py` | `bd770d39d20c208e980477e0186799f531364b03f16d76968ee69bacdc490a3d` |
| `.venv/lib/python3.12/site-packages/newton/_src/solvers/mujoco/constants.py` | `c624e55e200cee139472953f528a68aba46e215f98572d3ea64884916f9368b4` |
| `.venv/lib/python3.12/site-packages/mujoco_warp/_src/constraint.py` | `001a2e7630ca05a61b406daf0bca2f769f8a580f7134629d5b45f37bd8f473d1` |
| `.venv/lib/python3.12/site-packages/mujoco_warp/_src/collision_core.py` | `70efc41cee57876474cba322bf9a93c9119a7578c5de3828be5937c26df9dade` |
| `.venv/lib/python3.12/site-packages/mujoco/include/mujoco/mjmodel.h` | `3e9495c3abbdb8b3e418278e63a824a967bedfe51394e8f73929cf3ff7ce98ae` |
| `.venv/lib/python3.12/site-packages/newton-1.6.1.dist-info/METADATA` | `70a89880a5a024c49ab4aed29ac7d150dceed182f05bbeee6ea7d0680f4624b7` |
| `.venv/lib/python3.12/site-packages/mujoco-3.12.0.dist-info/METADATA` | `5e43553c4fc3471a3b48709a0c75c703c2687f4a655597b1d1a351158511c3cf` |
| `.venv/lib/python3.12/site-packages/mujoco_warp-3.12.0.dist-info/METADATA` | `9548aa279335315397e358375bec1bdd03666070c7f67ad2cdbbfb9304d83bc0` |


| 文件或对象 | SHA-256 |
| --- | --- |
| `R1A1/decision.json` | `aec22877d9d598b3ae8d3c45d010275e2690fa21587f96eee084d5efc7ce3153` |
| `R1A2/decision.json` | `f8bcf443d2ac660a66517a59071ecc6019a41102bc7184a5e260e128ed291744` |
| `R1A3/decision.json` | `09f13b42d366a83b5c5a111439280241932be52e3d502e2bf292a079da0d95f1` |
| `R1A4/decision.json` | `f2807e78a545b454b3a9c94695442839aef00b1056ecf05756d7267b402fdce2` |
| `R2A1/decision.json` | `94368ad65afd8de0d17b3bd830bf9c93a9c6f2af44daa5d10656ce48b570173a` |
| `R2A2/decision.json` | `8dbf79c5a244ddc3d8b1250d33da4b9e7cff5f62b2dbf50ce972389ba2f83cc5` |
| `R2A3/decision.json` | `bb5e8eb5efe77e89a09eb3201f69772334925d984a69d4ce2a92fdd79412eb35` |
| `R2A4/decision.json` | `bb310ea81de79a24dcbaab5232f2e485ad20740de16e5a8b3f9469052df0c9ec` |
| `R3A1/decision.json` | `c27de368325b94b615c27d93cf60d966d9cb59870b0bb0731f1ebf5f78f1de59` |
| `R3A2/decision.json` | `51616376bceb6e9dcde5cc2a942087054fe1b4f7dcb8fceb2bc6ed0d037687fd` |
| `R3A3/decision.json` | `bcb733cfb0333f4ce5da138a849ae94a29f6c02c94605acc035ca6574e86bd99` |
| `R3A4/decision.json` | `2660adaabd27da96ff8ede6213748f546deed631615e786cf40575b34d23c9fe` |
| `R4A1/decision.json` | `f6555c7bc5a3812c4327dfbb6b99bbdd1687a01f101f397653b80fc3fc0eef00` |
| `R4A2/decision.json` | `8cfd6114657be1167455bcb9c40d312956bae9cd29af2a75e88cd904c197879e` |
| `R4A3/decision.json` | `5839600226af51f4d14b6f7a7853f9e5096f1ffaedbe1f291ed1d3b39ada0f08` |
| `R4A4/decision.json` | `80bf1d21cf67e6800dd036b2ec8212930cf098e2e3c1be3cce7f7a44d0013ee6` |
| `R5A1/decision.json` | `4cd086e31d5371b84c19ec696b6d61c89e750e44e26a4b5ddcf6a02d97fde910` |
| `R5A2/decision.json` | `694dc65e0871dced77d986ff379ca1462e6b57494171b551696916c7ae992a6c` |
| `R5A3/decision.json` | `5ec18a64fb4c3356b0154ff6663b0eb91267e0486618bce95ce569d9d299dfda` |
| `R5A4/decision.json` | `42717640fd76d0185cd5807345af82ee54749a6b4197bea1c77d8433b7b12c10` |
| `R6A1/decision.json` | `9fe29b96a420612eace873038f07efa82f2ac99048c7bfcead246cdf0a1fd8f5` |
| `R6A2/decision.json` | `523612edbda66bf53a9069961425842090a5411b008e1e56928bbc47b48a078d` |
| `R6A3/decision.json` | `382c35c79b5e37b5f2d42aef2cd4969b1acc2224be4cc9a07ea1fd822bd85842` |
| `R6A4/decision.json` | `b36c658bc2126122dbb6a0a7780d9444ea5611055ad732cf15b4674056546f19` |


### A.7　隔离文件

| 文件或对象 | SHA-256 |
| --- | --- |
| `../IsaacLab/.venv/lib/python3.12/site-packages/importlib_metadata/__pycache__/__init__.cpython-312.pyc` | `e25f9fa32aaefd13715d19a9e8e6cbbd7cfd46668936be92af810fd0423df63b` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/importlib_metadata/__pycache__/_adapters.cpython-312.pyc` | `8313e7c541393c089a0d1e5cf2748379e86df40bf8ea093a2f5b15df6560b20c` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/importlib_metadata/__pycache__/_collections.cpython-312.pyc` | `ec93623dc0e48ae80b76b6c300868518c640e94fcb6625b8f21bf1651eb7e6da` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/importlib_metadata/__pycache__/_compat.cpython-312.pyc` | `4b59d03498eefffa3aa74b6ca1783adeb793c6dfbf28da7cf3c4c6921044ec6d` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/importlib_metadata/__pycache__/_context.cpython-312.pyc` | `bcad68840a83f722efccd6314654fabbc664206af68ba781fd084e28fce07ee5` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/importlib_metadata/__pycache__/_functools.cpython-312.pyc` | `c644cc7f230b06963a2c26e15cc7e68419f654c1455708a520302e7d21349fef` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/importlib_metadata/__pycache__/_itertools.cpython-312.pyc` | `69b48c2d8330f7a06c1776dd2ccefda47917587e4d69b1971fd94360753ea828` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/importlib_metadata/__pycache__/_meta.cpython-312.pyc` | `1a67ea3721253de67454da185e5a7e7d4d7142bc13fbdb0c1b5322634eddbcee` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/importlib_metadata/__pycache__/_text.cpython-312.pyc` | `28d31a367d1072bfe8578ce85072f1bb73309fffbffb083a7782d29f6cebc6d6` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/importlib_metadata/compat/__pycache__/__init__.cpython-312.pyc` | `bdf848e5328127a7428321a7b4cc013bcecf6e7f5d519ad6f5149a2869a91c7e` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/importlib_metadata/compat/__pycache__/py311.cpython-312.pyc` | `2fc5c86f07fed66d541f389e9b4a415c78872a7660fd64b57c5cd65f8ed0e28a` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/zipp/__pycache__/__init__.cpython-312.pyc` | `c376f52a47675518cb4e6dd52c5011cbee5adcc192ec4127e2dc474d23a88374` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/zipp/__pycache__/_functools.cpython-312.pyc` | `ee4430f8b04c45fd619644462f3ccef71d647f99b1c141d22b9e30bdcbecb213` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/zipp/__pycache__/glob.cpython-312.pyc` | `4caf2b443c2a3bc0ef1d80e0185017816e193c235fa4d00fea7fc2c874ce4479` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/zipp/compat/__pycache__/__init__.cpython-312.pyc` | `1b30f5a5ae48e2fed3e14cf14b6515528148d0a033667b2b3a78b66fc734c8ba` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/zipp/compat/__pycache__/overlay.cpython-312.pyc` | `5b624e43f05a9783d5ac05d8081fffca914ecc73c606228863fe0449042b8844` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/zipp/compat/__pycache__/py310.cpython-312.pyc` | `d96d3b2940f46569b4f294dc7030d5fb2f2cb1c580a40ee5e8f485a5c50f7249` |
| `../IsaacLab/.venv/lib/python3.12/site-packages/zipp/compat/__pycache__/py313.cpython-312.pyc` | `6df0d2c4b9f97b88cf607eb2c2293f0b22f527fe3a7d917f1a35c93308d37c8f` |


ZIP 内 SHA256SUMS 列出除清单自身以外的全部文件。外层 ZIP 摘要见同目录 exp5_13_delivery.zip.sha256。种子和扰动计划仅列摘要。
