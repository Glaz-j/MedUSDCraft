# Exp-5.14 双实例跨重生成 HSI 验收报告

**Case C 未通过**。Test 动作 17/36（47.2%），全门禁 2/12（16.7%）。达标至少需要 31 条成功轨迹和 9 件全通过资产。全体成功 32/54 条，执行 93/93 个子动作，成功 48/93。

## 1　严格首发总表

| 版本 | 划分 | Compile | Spec Valid | No-Shrinkage | Stable | Action SR | Full Gate | 去重错误 |
|---|---|---|---|---|---|---|---|---|
| Vanilla | Dev | 6/6 | 2/6 | 0/4 | 2/6 | 0/18 | 0/6 | 32 |
| Vanilla | Test | 12/12 | 10/12 | 4/6 | 8/12 | 3/36 | 1/12 | 26 |
| Vanilla | All | 18/18 | 12/18 | 4/10 | 10/18 | 3/54 | 1/18 | 58 |
| Rule Repair | Dev | 6/6 | 6/6 | 4/4 | 2/6 | 9/18 | 0/6 | 12 |
| Rule Repair | Test | 12/12 | 12/12 | 6/6 | 9/12 | 13/36 | 3/12 | 18 |
| Rule Repair | All | 18/18 | 18/18 | 10/10 | 11/18 | 22/54 | 3/18 | 30 |
| Exp-5.9 | Dev | 6/6 | 3/6 | 4/4 | 2/6 | 15/18 | 1/6 | 13 |
| Exp-5.9 | Test | 12/12 | 10/12 | 6/6 | 8/12 | 16/36 | 2/12 | 20 |
| Exp-5.9 | All | 18/18 | 13/18 | 10/10 | 10/18 | 31/54 | 3/18 | 33 |
| Exp-5.10 | Dev | 6/6 | 6/6 | 4/4 | 3/6 | 12/18 | 1/6 | 8 |
| Exp-5.10 | Test | 12/12 | 11/12 | 6/6 | 9/12 | 13/36 | 1/12 | 18 |
| Exp-5.10 | All | 18/18 | 17/18 | 10/10 | 12/18 | 25/54 | 2/18 | 26 |
| Exp-5.12 | Dev | 5/6 | 5/6 | 3/4 | 4/6 | 12/18 | 3/6 | 5 |
| Exp-5.12 | Test | 12/12 | 12/12 | 6/6 | 7/12 | 16/36 | 2/12 | 20 |
| Exp-5.12 | All | 17/18 | 17/18 | 9/10 | 11/18 | 28/54 | 5/18 | 25 |
| Exp-5.13 | Dev | 6/6 | 6/6 | 4/4 | 2/6 | 12/18 | 1/6 | 11 |
| Exp-5.13 | Test | 12/12 | 12/12 | 6/6 | 6/12 | 14/36 | 1/12 | 24 |
| Exp-5.13 | All | 18/18 | 18/18 | 10/10 | 8/18 | 26/54 | 2/18 | 35 |
| Exp-5.14 | Dev | 6/6 | 6/6 | 4/4 | 6/6 | 15/18 | 5/6 | 2 |
| Exp-5.14 | Test | 12/12 | 11/12 | 6/6 | 6/12 | 17/36 | 2/12 | 24 |
| Exp-5.14 | All | 18/18 | 17/18 | 10/10 | 12/18 | 32/54 | 7/18 | 26 |

历史六版沿用已锁定的 5.13 primary_scores，5.12 使用首发计零口径。外部无缩水只计十件。动作按整条轨迹的全部子动作成功计算。全门禁要求编译、规格、静置和三条轨迹同时通过。错误在同一资产内按码去重后求和。

![七版 Test](../exp5_14/diagnostics/test_history.png)

## 2　家族与根因

| 家族 | 版本 | 划分 | Compile | Spec Valid | No-Shrinkage | Stable | Action SR | Full Gate | 去重错误 |
|---|---|---|---|---|---|---|---|---|---|
| 外部孔轴 | 5.13 | Dev | 3/3 | 3/3 | 3/3 | 0/3 | 9/9 | 0/3 | 6 |
| 外部孔轴 | 5.13 | Test | 3/3 | 3/3 | 3/3 | 0/3 | 7/9 | 0/3 | 7 |
| 外部孔轴 | 5.13 | All | 6/6 | 6/6 | 6/6 | 0/6 | 16/18 | 0/6 | 13 |
| 外部孔轴 | 5.14 | Dev | 3/3 | 3/3 | 3/3 | 3/3 | 9/9 | 3/3 | 0 |
| 外部孔轴 | 5.14 | Test | 3/3 | 3/3 | 3/3 | 0/3 | 7/9 | 0/3 | 7 |
| 外部孔轴 | 5.14 | All | 6/6 | 6/6 | 6/6 | 3/6 | 16/18 | 3/6 | 7 |
| 外部槽面 | 5.13 | Dev | 1/1 | 1/1 | 1/1 | 1/1 | 0/3 | 0/1 | 1 |
| 外部槽面 | 5.13 | Test | 3/3 | 3/3 | 3/3 | 3/3 | 3/9 | 1/3 | 4 |
| 外部槽面 | 5.13 | All | 4/4 | 4/4 | 4/4 | 4/4 | 3/12 | 1/4 | 5 |
| 外部槽面 | 5.14 | Dev | 1/1 | 1/1 | 1/1 | 1/1 | 0/3 | 0/1 | 2 |
| 外部槽面 | 5.14 | Test | 3/3 | 3/3 | 3/3 | 3/3 | 4/9 | 1/3 | 4 |
| 外部槽面 | 5.14 | All | 4/4 | 4/4 | 4/4 | 4/4 | 4/12 | 1/4 | 6 |
| 内部滑动 | 5.13 | Dev | 1/1 | 1/1 | — | 0/1 | 0/3 | 0/1 | 4 |
| 内部滑动 | 5.13 | Test | 3/3 | 3/3 | — | 2/3 | 4/9 | 0/3 | 5 |
| 内部滑动 | 5.13 | All | 4/4 | 4/4 | — | 2/4 | 4/12 | 0/4 | 9 |
| 内部滑动 | 5.14 | Dev | 1/1 | 1/1 | — | 1/1 | 3/3 | 1/1 | 0 |
| 内部滑动 | 5.14 | Test | 3/3 | 2/3 | — | 2/3 | 6/9 | 1/3 | 4 |
| 内部滑动 | 5.14 | All | 4/4 | 3/4 | — | 3/4 | 9/12 | 2/4 | 4 |
| 内部旋转 | 5.13 | Dev | 1/1 | 1/1 | — | 1/1 | 3/3 | 1/1 | 0 |
| 内部旋转 | 5.13 | Test | 3/3 | 3/3 | — | 1/3 | 0/9 | 0/3 | 8 |
| 内部旋转 | 5.13 | All | 4/4 | 4/4 | — | 2/4 | 3/12 | 1/4 | 8 |
| 内部旋转 | 5.14 | Dev | 1/1 | 1/1 | — | 1/1 | 3/3 | 1/1 | 0 |
| 内部旋转 | 5.14 | Test | 3/3 | 3/3 | — | 1/3 | 0/9 | 0/3 | 9 |
| 内部旋转 | 5.14 | All | 4/4 | 4/4 | — | 2/4 | 3/12 | 1/4 | 9 |

**外部孔轴**　5.13 为 SETTLE_VELOCITY_HIGH ×6、STATIC_CONTACT_OR_SETTLING ×6、THIN_FLOOR_TUNNELING ×1。5.14 为 SETTLE_VELOCITY_HIGH ×3、STATIC_CONTACT_OR_SETTLING ×3、THIN_FLOOR_TUNNELING ×1。

**外部槽面**　5.13 为 THIN_FLOOR_TUNNELING ×3、SLOT_BLOCKED_OR_MISALIGNED ×2。5.14 为 SLOT_BLOCKED_OR_MISALIGNED ×3、THIN_FLOOR_TUNNELING ×3。

**内部滑动**　5.13 为 ARTICULATED_INTERPENETRATION ×2、JOINT_STROKE_INCOMPLETE ×2、SETTLE_VELOCITY_HIGH ×2、STATIC_CONTACT_OR_SETTLING ×2、UNVERIFIED_SELF_PENETRATION ×1。5.14 为 JOINT_STROKE_INCOMPLETE ×1、SETTLE_VELOCITY_HIGH ×1、SPEC_HACKING_VIOLATION ×1、STATIC_CONTACT_OR_SETTLING ×1。

**内部旋转**　5.13 为 JOINT_STROKE_INCOMPLETE ×3、SETTLE_VELOCITY_HIGH ×2、STATIC_CONTACT_OR_SETTLING ×2、ARTICULATED_INTERPENETRATION ×1。5.14 为 JOINT_STROKE_INCOMPLETE ×3、ARTICULATED_INTERPENETRATION ×2、SETTLE_VELOCITY_HIGH ×2、STATIC_CONTACT_OR_SETTLING ×2。

## 3　跨实例与静置裕度

两池均为相同六份 Dev 的独立原生生成，逐对程序、原生 USD 与规范化 USD 摘要均不同。公开分数为 K=3 独立重复的布尔多数与连续中位数。末速单位为 mm/s。冻结后另起新作者，动作按历史三轨迹判定。公开到盲测的差值同时受重新生成和探针变化影响。

| Dev | A 稳/动/全 | B 稳/动/全 | A 末速 | B 末速 | 重生成末速 | 重生成动作 | 全过 |
|---|---|---|---|---|---|---|---|
| ext_peg_5mm | 1/1/1 | 1/1/1 | 0.601 | 0.091 | 0.508 | 3/3 | 1 |
| ext_peg_3mm | 1/1/1 | 1/1/1 | 0.255 | 0.437 | 0.306 | 3/3 | 1 |
| ext_peg_2mm | 1/1/1 | 1/1/1 | 0.063 | 0.400 | 0.335 | 3/3 | 1 |
| ext_tray_i4h_lap | 1/0/0 | 1/0/0 | 0.001 | 0.004 | 0.001 | 0/3 | 0 |
| int_syringe_40mm | 1/1/1 | 1/1/1 | 0.034 | 0.000 | 0.001 | 3/3 | 1 |
| int_sterile_box_110 | 1/1/1 | 1/1/1 | 0.005 | 0.041 | 0.014 | 3/3 | 1 |

公开 A 全过后在重生成 Dev 仍全过 5/5。
公开 B 全过后在重生成 Dev 仍全过 5/5。
公开 AB 全过后在重生成 Dev 仍全过 5/5。


Set A 的 Stable 为 6/6，Full Gate 为 5/6。外部自由体末速达标 3/4。

Set B 的 Stable 为 6/6，Full Gate 为 5/6。外部自由体末速达标 4/4。

| 孔轴 | 支承 condim=6 | 末速 | 距 0.50 余量 | 状态 | 动作 | 全过 |
|---|---|---|---|---|---|---|
| ext_peg_5mm | 2/2 | 0.508 | -0.008 | LOW_SETTLE_MARGIN | 3/3 | 1 |
| ext_peg_3mm | 2/2 | 0.306 | 0.194 | 达标 | 3/3 | 1 |
| ext_peg_2mm | 2/2 | 0.335 | 0.165 | 达标 | 3/3 | 1 |
| ext_peg_1_5mm | 2/2 | 3.264 | -2.764 | 超硬限 | 1/3 | 0 |
| ext_peg_dual_3_2mm | 3/3 | 1.117 | -0.617 | 超硬限 | 3/3 | 0 |
| ext_peg_hex_2mm | 2/2 | 2.512 | -2.012 | 超硬限 | 3/3 | 0 |

孔轴 2/6 达到安全裕度，3/6 通过硬静置。全体有 3 件动作全过但静置失败。

## 4　刚体、微扰和槽面

冻结规则中的实际调用为 link_audit、envelope、section_issues、mesh_defects。指导文件字节数为 1047。下表是对封存件的独立复算，未进入冻结模块的诊断仅供分析。

| 关节 | 逐连杆实体 | 开口边 | 非流形边 | 理想 mm | 微扰 mm | 受载 mm | 三次行程比 % | 自修 | 动作 |
|---|---|---|---|---|---|---|---|---|---|
| int_syringe_40mm | 14 / 3 | 0 | 0 | 0.00000 | 0.014 | 0.000 | 99.62 / 99.62 / 99.62 | 1 | 3/3 |
| int_sterile_box_110 | 1 / 1 | 0 | 0 | 0.00027 | 0.149 | 0.180 | 100.20 / 99.72 / 99.68 | 3 | 3/3 |
| int_syringe_5ml_25mm | 338 / 6 | 0 | 14 | 0.00000 | 0.001 | 0.000 | 0.00 / 0.00 / 0.00 | 6 | 0/3 |
| int_syringe_50ml_65mm | 154 / 3 | 0 | 0 | 0.00000 | 0.067 | 0.000 | 99.77 / 99.77 / 99.77 | 3 | 3/3 |
| int_trocar_sheath_35mm | 1 / 2 | 0 | 0 | 0.00000 | 0.042 | 0.000 | 99.57 / 99.57 / 99.57 | 0 | 3/3 |
| int_sterile_box_compact | 2 / 2 | 0 | 0 | 0.00000 | 0.134 | 1.242 | -0.33 / -2.73 / -2.94 | 1 | 0/3 |
| int_surgical_scissor | 2 / 1 | 0 | 0 | 0.00000 | 0.045 | 0.098 | 0.00 / 0.00 / 0.00 | 1 | 0/3 |
| int_needle_holder | 1 / 1 | 0 | 0 | 0.00000 | 0.000 | 1.200 | 0.00 / -0.00 / 0.00 | 0 | 0/3 |

逐刚体合并视觉几何并按评分器方法焊接与提取。25 点全程含端点，视觉与启用代理分别双向取样。名义限 0.15 mm。独立施加 ±0.20 mm 横移和 ±0.5° 微偏转，名义距离绝对值 ≤0.15 mm 的点与对侧实体视为近配合，仅在其余区域查 >0.20 mm。该近似与有限采样可能误判。受载列为评分器三轨迹可用视觉峰值的最大值，缺测不按零计。

![诊断](../exp5_14/diagnostics/margin_and_overlap.png)

| 槽面 | 工具 | 末速 mm/s | 通过 | 失败原因 |
|---|---|---|---|---|
| ext_tray_i4h_lap | cylinder | 5.727 / 3.381 / 1.589 | 0/3 | SLOT_BLOCKED_OR_MISALIGNED, SLOT_FLOOR_TUNNEL |
| ext_tray_i4h_lap | bar_18 | 8.720 / 6.370 / 11.816 | 0/3 | SLOT_FLOOR_TUNNEL |
| ext_tray_i4h_lap | bar_16 | 8.841 / 5.570 / 1.119 | 0/3 | SLOT_FLOOR_TUNNEL |
| ext_tray_i4h_lap | bar_14 | 4.029 / 5.861 / 9.909 | 0/3 | SLOT_FLOOR_TUNNEL |
| ext_tray_i4h_lap | forceps | 6.536 / 7.438 / 3.260 | 1/3 | SLOT_FLOOR_TUNNEL |
| ext_tray_i4h_lap | scissors | 4.196 / 8.603 / 5.375 | 0/3 | SLOT_BLOCKED_OR_MISALIGNED, SLOT_FLOOR_TUNNEL |
| ext_tray_i4h_lap | hook | 6.664 / 4.138 / 7.099 | 0/3 | SLOT_FLOOR_TUNNEL |
| ext_tray_i4h_clamp | grasper_400049 | 9.271 / 2.287 / 20.434 | 1/3 | THIN_FLOOR_TUNNELING |
| ext_tray_i4h_clamp | grasper_400093 | 9.614 / 1.695 / 3.446 | 2/3 | SLOT_BLOCKED_OR_MISALIGNED |
| ext_tray_desktop_220 | cylinder_15 | 5.995 / 3.323 / 5.351 | 0/3 | THIN_FLOOR_TUNNELING |
| ext_tray_desktop_220 | bar_12 | 4.517 / 13.778 / 3.322 | 1/3 | SLOT_BLOCKED_OR_MISALIGNED |
| ext_tray_desktop_220 | bar_10 | 7.186 / 5.432 / 15.203 | 0/3 | THIN_FLOOR_TUNNELING |
| ext_tray_stepped_rack | socket_1 | 缺测 / 缺测 / 缺测 | 3/3 | — |
| ext_tray_stepped_rack | socket_2 | 缺测 / 缺测 / 缺测 | 3/3 | — |
| ext_tray_stepped_rack | socket_3 | 缺测 / 缺测 / 缺测 | 3/3 | — |
| ext_tray_stepped_rack | socket_4 | 缺测 / 缺测 / 缺测 | 3/3 | — |

## 5　24 条提案与提交

完成 24 条，提交 6 条，K=3 配对重复 336 次，同池复用 176 件次。两池各自否决。首次新增闭合、微扰或端位覆盖若两池均有真实关节变化且都非劣，可按 NEW COVERAGE 提交，单列且不视为成绩增益。

| 编号 | 路由 | 提案 | 判定 | Commit | A 稳/动/全 | B 稳/动/全 |
|---|---|---|---|---|---|---|
| R1A1 | bore | 按通用类型调用一次 api.socket 完成几何重建。双组 K3 回归待验证。 | A CATASTROPHIC REGRESSION  | — | 1/0/0 | 2/1/1 |
| R1A2 | slot | 仅对托盘调用一次 api.tray 重建碰撞几何。A、B 两组的 K3 回归尚未验证。 | DUAL NONINFERIOR + T1 COMMIT  | v01-f450f375ca | 2/0/0 | 3/1/1 |
| R1A3 | projection | 在既有托盘重建之后，按已提供的规格区间调用两项夹紧 API。A、B 两组的 K3 回归尚未验证。 | B CATASTROPHIC REGRESSION  | — | 2/0/0 | 3/1/1 |
| R1A4 | closure | 仅替换 sim_free_checks.py，汇总截面实测值、网格缺陷计数和连杆边计数，给出定向重建指令。本轮只验证静态几何前置条件，A、B 两组 K3 回归尚未验证。 | A TARGET FAMILY WORSE  | — | 2/0/0 | 3/1/1 |
| R2A1 | bore | 销和座孔经 api.socket 重建后，仅在实测承载碰撞体上启用六维接触，补齐绑定材料缺失的扭转和滚动摩擦长度。共用材料采用最小支承半径。双组 K3 尚未验证。 | DUAL NONINFERIOR + T1 COMMIT  | v02-701a903ca3 | 4/3/0 | 3/4/1 |
| R2A2 | projection | 在既有碰撞几何重建后、承载摩擦长度推导前执行一次质量与摩擦联合投影。可选规格字段缺失时跳过对应操作。A、B 两组 K3 尚未验证。 | DUAL NONINFERIOR + T1 COMMIT  | v03-c98e0d332b | 4/3/2 | 5/4/3 |
| R2A3 | closure | 仅替换静态检查模块。汇总截面实测、网格缺陷与每个连杆的闭合实体及边计数，给出面材质分区或闭合实体重建指令。A、B 两组 K3 尚未验证。 | A TARGET FAMILY WORSE  | — | 4/3/2 | 5/4/3 |
| R2A4 | sweep | 完整替换静态检查模块，纳入截面、网格和连杆实体校验。拒绝不完整扫掠，分别报告名义与扰动超限的峰值、姿态、连杆对和见证点。A、B 两组 K3 尚未验证。 | DUAL NONINFERIOR + T1 COMMIT  | v04-b2f80be11f | 5/4/3 | 5/4/3 |
| R3A1 | relief | 在当前为空的作者指南中加入一条滑动副局部修形规则。A、B 两组的 K3 效果尚未验证。 | B T1 BINARY LOSS  | — | 5/4/3 | 5/4/3 |
| R3A2 | shoe | 保留既有重建、规格投影和摩擦规则。新增一条承载响应规则，正值时间常数下限为两步，阻尼比下限随相对承载半径从 1.0 平滑升至 1.4。双组 K3 尚未验证。 | A T1 BINARY LOSS ／ B T1 BINARY LOSS  | — | 5/4/3 | 5/4/3 |
| R3A3 | spin | 仅调整六维承载接触中缺省滚动摩擦长度的比例，使其随相对支承半径在 0.125 至 0.20 之间变化。共享材料按最小实测支承半径计算，并保留材料滑动摩擦、扭转长度规则及显式参数。双组 K3 尚未验证。 | DUAL NONINFERIOR + T1 COMMIT  | v05-639973de5f | 6/4/4 | 6/4/4 |
| R3A4 | sector | 为空的作者指南新增一条按转动副类型生效的扇区重建规则。当前证据仅支持将其作为几何鲁棒性提案，双组 K3 效果待验证。 | A T1 BINARY LOSS ／ B T1 BINARY LOSS  | — | 6/4/4 | 6/4/4 |
| R4A1 | relief | 在当前空白的作者指南中加入一条等体积侧向重塑规则，分别测量可见实体和启用碰撞代理的最低高度。A、B 两组的 K3 效果尚未验证。 | DUAL NONINFERIOR + T1 COMMIT  | v06-41bf23ae88 | 6/5/5 | 6/5/5 |
| R4A2 | spin | 六维承载接触沿用实测面积等效半径，共用材料取最小半径。仅在两种力臂均未显式编写时按相对半径重分配，转移量上限为动摩擦系数乘承载半径的 10%。滑动摩擦沿用原规则。双组 K3 尚待验证。 | A TARGET FAMILY WORSE ／ B T1 BINARY LOSS  | — | 6/5/5 | 6/5/5 |
| R4A3 | damp | 保留既有编译规则，在承载循环中加入一次法向响应校准。将浅接触阻抗向原上限推进四分之三，并设置正格式时间常数和临界阻尼比下限。角向摩擦与几何沿用现有规则。双组 K3 效果尚待验证。 | A T1 BINARY LOSS ／ B T1 BINARY LOSS  | — | 6/5/5 | 6/5/5 |
| R4A4 | shoe | 以最大实测承载面积为基准，仅对带正格式接触参考的小承载面加宽阻抗过渡带，增幅上限暂取 25%。保留宽面响应及既有编译规则。A、B 两组 K3 尚待验证。 | A T1 BINARY LOSS ／ B T1 BINARY LOSS  | — | 6/5/5 | 6/5/5 |
| R5A1 | split | 按投影面积和接合高度识别宽底板。新底板按上层四分之三切分，已有分层时只更新上层。上层采用直接格式接触参考和随层厚缩放的窄阻抗过渡带。双组 K3 和圆柱末速尚待验证。 | A TARGET FAMILY WORSE ／ A CYLINDER SPEED ／ B T1 BINARY LOSS ／ B TARGET FAMILY WORSE ／ B CYLINDER SPEED  | — | 6/5/5 | 6/5/5 |
| R5A2 | tail | 按共面接合和投影面积识别唯一槽底，沿原厚度等体积切分，仅将上层的阻抗拐点移至原拐点的四分之一。保留既有重建、规格投影和承载摩擦规则。A、B 两组 K3 和圆柱末速尚未验证。 | B T1 BINARY LOSS  | — | 6/5/5 | 6/5/5 |
| R5A3 | spin | 仅给缺省滚动力臂增加一个随相对承载半径差平方变化的修正，增量最多为动摩擦系数乘实测面积等效半径的 2.5%。共享材料仍取最小实测半径，保留显式角向参数和滑动摩擦。双组 K3 待验证。 | A T1 BINARY LOSS  | — | 6/5/5 | 6/5/5 |
| R5A4 | sector | 在原指南末尾追加一条转轴同心圆弧重塑规则。重建后的 USD 几何、完整包络及 A、B 两组 K3 非劣性均待验证。 | A T1 BINARY LOSS ／ B T1 BINARY LOSS  | — | 6/5/5 | 6/5/5 |
| R6A1 | floor | 在原槽底上同时写入直接参考 [-30000, -348] 和窄过渡阻抗。240 Hz 下名义 K·dt² 约为 0.521，按所写 dmax 修正后约为 0.523，b·dt 约为 1.45。保留整块底板和原位姿。A、B 两组 K3 的穿透、稳定性和子动作表现均待验证。 | A TARGET FAMILY WORSE ／ B T1 BINARY LOSS ／ B TARGET FAMILY WORSE ／ B CYLINDER SPEED  | — | 6/5/5 | 6/5/5 |
| R6A2 | tail | 按最低承载面、最大投影面积和槽壁接合面识别唯一底板。沿原厚度分层，上层占三分之二，仅将上层 mjc:solimp 的幂次增加 2。下层继承原接触参数。A、B 两组 K3 的峰值、末速和子动作结果尚未验证。 | A CYLINDER SPEED ／ B ERROR COUNT UP  | — | 6/5/5 | 6/5/5 |
| R6A3 | damp | 将水平承载盒的阻抗过渡幂次设为 1，正格式时间常数和阻尼比分别取两步与临界阻尼为下限。沿用既有几何、质量和摩擦规则。同一碰撞盒的法向响应也作用于上表面，双组 K3 沉降与插入结果尚待验证。 | B T1 BINARY LOSS  | — | 6/5/5 | 6/5/5 |
| R6A4 | spin | 保留实测面积等效半径、六维接触和共享材料取最小半径的规则。以全场最小有效承载半径为基准，按半径比将较宽承载面的缺省滚动力臂最多降低 25%。保留既有扭转力臂推导、显式参数和滑动摩擦。同一材料的其他接触也会继承该力臂。双组 K3 尚未验证。 | A T1 BINARY LOSS ／ A TARGET FAMILY WORSE ／ B T1 BINARY LOSS  | — | 6/5/5 | 6/5/5 |

![提案曲线](../exp5_14/diagnostics/dual_evolution.png)

## 6　冻结及完整性

H0 的 8 类边界用新副本运行 19 遍，合计 152 次。实际通过干跑的 Python 提案 20 条，对应 160 项边界检查，含指导的通过检查共 192 项。双池单件干跑最大耗时 0.569 秒，预计算几何另计。

冻结后作者统一为 gpt-6.2-sol low。静态修订次数分布 {0: 12, 1: 3, 3: 2, 6: 1}，达到六次上限 1 件，仍有静态意见 1 件，预览 NumPy 回退记录 3 次。评分仅取原锁定产物。

| 资产 | 自修 | 放行 | 错误码 | 未决静态意见 |
|---|---|---|---|---|
| ext_peg_5mm | 0 | 1 | — | — |
| ext_peg_3mm | 0 | 1 | — | — |
| ext_peg_2mm | 0 | 1 | — | — |
| ext_tray_i4h_lap | 0 | 1 | SLOT_BLOCKED_OR_MISALIGNED, THIN_FLOOR_TUNNELING | — |
| int_syringe_40mm | 1 | 1 | — | — |
| int_sterile_box_110 | 3 | 1 | — | — |
| ext_peg_1_5mm | 0 | 1 | SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING, THIN_FLOOR_TUNNELING | — |
| ext_peg_dual_3_2mm | 0 | 1 | SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING | — |
| ext_peg_hex_2mm | 0 | 1 | SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING | — |
| ext_tray_i4h_clamp | 0 | 1 | SLOT_BLOCKED_OR_MISALIGNED, THIN_FLOOR_TUNNELING | — |
| ext_tray_desktop_220 | 0 | 1 | SLOT_BLOCKED_OR_MISALIGNED, THIN_FLOOR_TUNNELING | — |
| ext_tray_stepped_rack | 0 | 1 | — | — |
| int_syringe_5ml_25mm | 6 | 0 | JOINT_STROKE_INCOMPLETE, SPEC_HACKING_VIOLATION | Section chamber_profile. nominal ID 15.9577, best measurable ID 16.0242526733797, matching sections 3 Build a continuous coaxial annular bore with nominal inner diameter 15.957691216057308 mm throughout the specified stroke. Measure the inner wall. |
| int_syringe_50ml_65mm | 3 | 1 | SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING | — |
| int_trocar_sheath_35mm | 0 | 1 | — | — |
| int_sterile_box_compact | 1 | 1 | ARTICULATED_INTERPENETRATION, JOINT_STROKE_INCOMPLETE | — |
| int_surgical_scissor | 1 | 1 | JOINT_STROKE_INCOMPLETE, SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING | — |
| int_needle_holder | 0 | 1 | ARTICULATED_INTERPENETRATION, JOINT_STROKE_INCOMPLETE, SETTLE_VELOCITY_HIGH, STATIC_CONTACT_OR_SETTLING | — |

作者共审计 767 条命令，自身 runtime 路径命中 49 条，待复核 0 条。规则 AST、身份与路径正则扫描通过，冻结闭包和候选依赖已复核。

| 范围 | SHA-256 |
|---|---|
| specs/medspec_bench_v1.json | 7d179524b280f5683e0ae4b48639988f113f67d9a1af7cf0343f7ed212922fdb |
| exp5_2/holdout/seed.hex | e476a3211868367cec988dcaa8b5ab2b78ec8586ace806063c3388e817f8f8e2 |
| exp5_2/holdout/probe_plan.json | 1b2187bbd3fb48f7bfd56affdac151772e124bd02ac96561cc6573b67ba9311b |
| exp5_3/holdout/seed.hex | 5c9240072e185ca34327ec2fb2eed32323b6d1dcf1a0e3479f9f55acd5769d6c |
| exp5_3/holdout/probe_plan.json | 4818285bcaa088c891c2f20d6717604c4b1da313d52c93910cf678a5f2ae41cb |
| harness/mechanical_gate.py | a90a2d19e4959eb18bab8653e86cb33afffe7bedb8027634edfb4cf2760d5430 |
| USDCraft 全树（不含 .git） | 6698829b94239eaccdc2df148193e90d271ef889f4d5928aaccc467145196f09 |
| 宿主 Python | 6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410 |
| ../usdcraft/.venv | 40f8a4805bf24c1b233d21155ccf2c9dc7e036f7234d464738a42d341403de15 |
| ../IsaacLab/.venv | 80f0037bdc64363679b696c81eeaba700e1b4d13c5e387e57ec635e535f64ad5 |
| ../lerobot/.venv | aace7267443a7499576fa9b02a17c165ec697671a3287bcfa1148f0e52393de8 |
| ../i4h-sim/.venv | 432e2f048717fe5af8c41d0cef5bb6c0cc71040953eb5026ddf745cf2e179465 |
| /usr/lib/python3 | 9293cc22362d9583f783b0d582195fb69b6d0f87de0bdc400461983b90400d07 |
| /usr/lib/python3.12 | eacac608b3d96ec6fd473bad68bbd8e498144e4882b8324cdfe8e2e747e23467 |
| /usr/local/lib/python3.12 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| newton_compiler_rules.py | 5639066cc6836617d84f689aa53aa4059ccafe15c60a7b5e3dc311fd316e587e |
| sim_free_checks.py | b25aeabbd0c27d79b813214ad43f1e11ada1d4525d13ca7963a677d92ad19cec |
| author_guidance.md | 032745dc3a2083358cd22340ee228a2526b5c1c84b226a6aa7129faab3ddc401 |
| 冻结闭包 | 7bcddd622f306dde2987e6ca1a2c00e6c79805d9e8fa10ed67512ea2c540d2cf |
| 候选账本 | d61822666886fa222e945d21a908866f9f69dda5687abb45fc54cf1a19438987 |

初始、冻结、候选锁、盲测后、交付五阶段的上游、四个虚拟环境和宿主 Python 清单逐字节一致。锁定全部资产后按原种子复算历史计划并核对。全量明细见 exp5_14_hashes.json。交付包内 SHA256SUMS 覆盖清单以外全部条目，外层 SHA-256 独立存放。

## 7　Exp-5.15 建议

距 Test 门槛还需至少 14 条成功轨迹与 7 件全过资产。
最后一轮继续只在 Dev 上确定提案。按家族报告受载最大值、失败率及静置高分位数，区分动作通过后被静置否决与行程本身不足的两类。将新生成实例保留为仅一次验收的额外 Dev 复核组，避免同一对样本反复选择造成偏差。

## 8　验收复核与最后一轮的优先级

**同规格迁移。** 5.13 的公开终版与本轮双池通过的是相同五份 Dev 规格。按逐件交集计算，5.13 重生成保留 1/5，本轮 A、B 分别保留 5/5。两组对照的是同六份规格，不能把两次 5/5 相加当作十个独立样本。本轮 18 件首发均只有一次原生调用，0 重启，0 换件，0 评分后回流。六次静态修订仍有残余意见的 25 mm 滑动件按原产物计分。预览日志中的 NumPy 回退不参与计分。

**提升来自哪里。** 对比 5.13，全体新增 6 条成功轨迹，其中滑动增加 5 条，槽面增加 1 条。新增的 5 件全过由孔轴贡献 3 件、滑动贡献 2 件。Test 的 Stable 仍为 6/12，逐件去重错误仍为 24。Test 三个孔轴全部超速，其中双孔与六角孔均为 3/3 动作通过。65 mm 滑动件也达到 3/3，但末速为 1.947 mm/s。仅解决这三件的静置问题，Test 全过也只有 5/12，仍需修复动作失败。六件孔轴的 13 个支承碰撞体都写入了 condim=6。接触维度覆盖没有保证速度裕度。

**闭合审计的直接证据。** 110° 盒的盖体初检为 0 个闭合实体、0 条开口边和 61 条非流形边，三次静态修订后两连杆各有 1 个闭合实体，三轨迹通过。35 mm 套管首稿即为 1 与 2 个闭合实体，无静态返修，三次行程比约 99.57%，三轨迹均通过。套管的跨版本改善不能单独归因于预检修复。8 件关节均完成 25 姿态 × 2 种几何检查，最终未出现不可审计错误。

**微扰的边界。** 紧凑盒初稿的视觉和碰撞代理微扰互穿均为 0.226737 mm，静态返修后降至 0.133537 mm，受载仍达 1.242 mm。持针器离线微扰为零，受载为 1.200 mm。剪的受载互穿约 0.098 mm，行程接近零。40 mm 与 65 mm 滑动件的受载互穿为零。25 mm 件测得的内径为 16.024253 mm，标称 15.957691 mm，偏大约 0.06656 mm，规格和动作均失败。几何通过不能替代驱动和负载检查。

**冲击探索。** 公开终版圆柱末速为 A 5.159、B 2.772 mm/s，未实现两池均低于 4 的目标。R5A1、R5A2、R6A1、R6A2 四条的 A/B 末速依次为 5.915/9.973、2.963/1.906、2.349/5.008、4.091/3.413 mm/s。R5A2 虽达到圆柱目标，却在 B 失去一件孔轴的静置裕度。其 USD-Diff 在槽面作用域外记录到网格变化，不能仅凭该次结果把退化归因于槽底接触参数。四条均未提交，R5 零提交后 R6 首槽切换到另一机制。全部 6 条提交都来自双池非劣条件下的 T1 二值增益，没有使用平局新增覆盖路径。

**证据强度。** 44 条独立微物理重放有 17 条与对应 K1 轨迹 CSV 字节相同。其余只作同工况参考。每项得分均来自独立硬评测器。K=3 覆盖重复测量，双池覆盖两个原生实例，两者都不能估计所有新实例的成功概率。

**Exp-5.15 建议。** 优先在 Dev 固定未受提案影响的已验证产物，另行记录同源码重复编译的三角面与顶点差异。对受影响件按家族验证静置末速的最坏值和多次重生成分布。对滑动和旋转分别记录受载相对姿态与双向行程，利用公开偏斜分布校准组合扰动，保持几何门限与真实配合面不变。槽面分别跟踪首次冲击峰值、末段下沉和末速，三项共同验收。保持 Test 一次性封存盲测，禁止将上述单件现象写成身份规则。
