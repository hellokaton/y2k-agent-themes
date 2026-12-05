#!/usr/bin/env python3
"""T3 Code × QQ 复古主题生成器：一副骨架 CSS + 六套色板 -> 三个主题 JSON。
用法：build.py            正常构建三个文件
      build.py --preview <qq2007-hualun|qq2006-classic|qq-qzone-zangai> <light|dark>
               把该色板强制写进 qq-qzone-zangai.json 预览，截完图再运行 build.py 复原。
只用标准库；素材在 ./assets。"""
# 六套色板（SPEC §6）。键名省略 --q- 前缀。
def P(**kw): return {k.replace('_','-').rstrip('-'):v for k,v in kw.items()}

HUALUN_LIGHT = P(
 title_bg="linear-gradient(180deg,#8cc2f2 0,#6db3ee 2px,#4a98e2 3px,#4291de 40%,#4f9ce6 75%,#5fa8ee 100%)", title_fg="#fff", title_border="#2f74bd",
 frame="#cfe4f7", paper="#fcfeff", paper_border="#8db8e2", text="#1a2a3a", muted="#6b7f93", me="#0a8a3c", peer="#1464c8",
 side_bg="#d9ecfa", side_border="#9cc4e8", group_bg="linear-gradient(180deg,#eef6fd,#d5e7f8)", group_border="#a9cdee", group_fg="#1d4f85",
 row_hover_bg="#c7e2f9", row_hover_border="#8ebce3", sel_bg="linear-gradient(180deg,#fff5cc,#ffe08a)", sel_border="#e0a93a", sel_fg="#3a2a00",
 strip_bg="linear-gradient(180deg,#f3f9ff,#d9ebfb)", strip_border="#a9cdee", strip_fg="#2c5f94",
 input_bg="#ffffff", input_border="#7f9db9",
 btn_bg="linear-gradient(180deg,#ffffff,#cfe6fb)", btn_border="#5a8fc8", btn_fg="#17385e",
 btn_primary_bg="linear-gradient(180deg,#4f9ee8,#2a78d0)", btn_primary_border="#1d5da3", btn_primary_fg="#fff",
 menu_bg="#ffffff", menu_border="#7ba7d6", menu_hl_bg="#316ac5", menu_hl_fg="#fff",
 tip_bg="#ffffe1", tip_fg="#000", tip_border="#000",
 thumb="linear-gradient(90deg,#c9e0f6,#9cc4ea)", thumb_border="#7fa9d6", track="#eaf3fb", code_bg="#f4f9fe", code_border="#b9d5ef",
 icon="#2a6fc0", focus="#fcb833", avatar_ring="#70a4d4", selection_bg="#ffe699", selection_fg="#112233",
 me_name='"@ME@"', peer_name='"T3 Agent"', strip_label='""', glow="none", dash="solid", tbmid="#2870c8", acc="#2a78d0",
)
HUALUN_DARK = P(
 stop="#ffb0b0", link="#7fdcff",
 title_bg="linear-gradient(180deg,#2a7494 0,#1e6180 2px,#13506c 3px,#124a65 40%,#17566f 75%,#1b6079 100%)", title_fg="#eaf8ff", title_border="#08202c",
 frame="#0d2230", paper="#0a1820", paper_border="#24516a", text="#dcedf5", muted="#92b4c4", me="#6fe0a8", peer="#6fd0ff",
 side_bg="#0b1d28", side_border="#1d4257", group_bg="linear-gradient(180deg,#17384b,#112b3a)", group_border="#24516a", group_fg="#b4e4f8",
 row_hover_bg="#163446", row_hover_border="#2c6480", sel_bg="linear-gradient(180deg,#4a3f1c,#3b3113)", sel_border="#a8862f", sel_fg="#ffe9a8",
 strip_bg="linear-gradient(180deg,#17384b,#0f2a38)", strip_border="#24516a", strip_fg="#a8dcf2",
 input_bg="#08141b", input_border="#2c6480",
 btn_bg="linear-gradient(180deg,#1f5670,#153d52)", btn_border="#3d8aad", btn_fg="#e0f5ff",
 btn_primary_bg="linear-gradient(180deg,#1f7ba3,#14607f)", btn_primary_border="#6fd0f0", btn_primary_fg="#fff",
 menu_bg="#12303f", menu_border="#2c6480", menu_hl_bg="#1d7399", menu_hl_fg="#fff",
 tip_bg="#2e2b17", tip_fg="#f6eeb4", tip_border="#6b6230",
 thumb="linear-gradient(90deg,#1d4a60,#2b6684)", thumb_border="#3d8aad", track="#0b1d28", code_bg="#0c212d", code_border="#1d4257",
 icon="#7fd8f5", focus="#d9a53a", avatar_ring="#3d8aad", selection_bg="#1f5f7e", selection_fg="#f1fbff",
 me_name='"@ME@"', peer_name='"T3 Agent"', strip_label='""', glow="none", dash="solid", tbmid="#124a65", acc="#38c6ee",
)
CLASSIC_LIGHT = P(
 title_bg="linear-gradient(180deg,#73a7db 0,#5ea7e7 2px,#2182da 3px,#1679d4 9px,#308ce0 45%,#4ba2ee 75%,#5eb0f5 100%)", title_fg="#fff", title_border="#154692", title_hi="inset 0 1px 0 #154692",
 frame="#4f9ae8", paper="#ffffff", paper_border="#356faf", text="#000000", muted="#5a6f87", me="#2d794b", peer="#210f95",
 side_bg="#f4faff", side_border="#5b9ae0", group_bg="linear-gradient(180deg,#ffffff,#d8ebfc)", group_border="#8cb8ea", group_fg="#071e81",
 row_hover_bg="#d9ecff", row_hover_border="#7fb2ea", sel_bg="linear-gradient(180deg,#ffeaa8,#ffd45e)", sel_border="#e59a1a", sel_fg="#3a2600",
 strip_bg="linear-gradient(180deg,#eaf5ff,#bfdcf8)", strip_border="#6fa6e6", strip_fg="#071e81",
 input_bg="#ffffff", input_border="#7f9db9",
 btn_bg="linear-gradient(180deg,#ffffff,#9fd4ff)", btn_border="#00558e", btn_fg="#142846",
 btn_primary_bg="linear-gradient(180deg,#ffffff,#9fd4ff)", btn_primary_border="#00558e", btn_primary_fg="#142846",
 menu_bg="#ffffff", menu_border="#0a56b8", menu_hl_bg="#316ac5", menu_hl_fg="#fff",
 tip_bg="#ffffe1", tip_fg="#000", tip_border="#000",
 thumb="linear-gradient(90deg,#b2cde8,#8cb2d8)", thumb_border="#78a5d7", track="#e9f2fb", code_bg="#f3f9ff", code_border="#9cc4f0",
 icon="#1f6fd2", focus="#fcb833", avatar_ring="#5b9ae0", selection_bg="#316ac5", selection_fg="#fff",
 me_name='"@ME@"', peer_name='"T3 Agent"', strip_label='""', glow="none", dash="solid", tbmid="#2a6fc8", acc="#1f6fd2", bold="700", box_radius="4px", btnrow="28px", send_right="0px", send_bottom="4px", send_h="20px", body_pb="0px", infobar_display="block", infobar_text='"QQ 安全提示：交谈中请勿轻信汇款、中奖信息，谨防 Agent 删库跑路"', infobar_bg="linear-gradient(180deg,#ffffff,#b6d5f5)", infobar_border="#84a6c6", infobar_fg="#071e81", title_img="#5eb0f5",
)
# QQ 2006 深色：保留 2006 蓝的色相，做成深夜蓝（用户 2026-12-04 指定的色值）；石墨皮肤的灰棕色留给将来单独的「QQ2010 石墨」主题。
CLASSIC_DARK = P(
 stop="#ffb0b0", link="#8cc8ff",
 title_bg="linear-gradient(180deg,#0b2347,#123a6b)", title_fg="#e8f0fb", title_border="#071a36", title_hi="inset 0 1px 0 #2a5a94",
 frame="#0f1f38", paper="#0e1626", paper_border="#2a4570", text="#dbe6f5", muted="#9fb3cf", me="#7fd6a0", peer="#9cc4ff",
 side_bg="#0c1830", side_border="#1a3358", group_bg="#12264a", group_border="#2a4570", group_fg="#b5cdf5",
 row_hover_bg="#14284a", row_hover_border="#2a4570", sel_bg="#1d4f8f", sel_border="#3a78c4", sel_fg="#ffffff",
 strip_bg="linear-gradient(180deg,#12264a,#0f1f38)", strip_border="#2a4570", strip_fg="#b5cdf5",
 input_bg="#0b1424", input_border="#2a4570",
 btn_bg="linear-gradient(180deg,#1d3a6a,#142a50)", btn_border="#3a62a8", btn_fg="#dfeaff",
 btn_primary_bg="linear-gradient(180deg,#1d3a6a,#142a50)", btn_primary_border="#3a62a8", btn_primary_fg="#dfeaff",
 menu_bg="#12264a", menu_border="#2a4570", menu_hl_bg="#1d4f8f", menu_hl_fg="#fff",
 tip_bg="#2e2b17", tip_fg="#f6eeb4", tip_border="#6b6230",
 thumb="linear-gradient(90deg,#1d3a6a,#2a4f88)", thumb_border="#3a62a8", track="#0c1830", code_bg="#13203a", code_border="#2a4570",
 icon="#8cc8ff", focus="#d9a53a", avatar_ring="#3a78c4", selection_bg="#1d4f8f", selection_fg="#fff",
 me_name='"@ME@"', peer_name='"T3 Agent"', strip_label='""', glow="none", dash="solid", tbmid="#123a6b", acc="#5db7ff", bold="700", box_radius="4px", btnrow="28px", send_right="0px", send_bottom="4px", send_h="20px", body_pb="0px", infobar_display="block", infobar_text='"QQ 安全提示：交谈中请勿轻信汇款、中奖信息，谨防 Agent 删库跑路"', infobar_bg="#12264a", infobar_border="#2a4570", infobar_fg="#dbe6f5",
)
ZANGAI_DARK = P(
 stop="#ffb0b0",
 title_bg="linear-gradient(180deg,#4f2358 0%,#33173c 49%,#281030 51%,#3b1a46 100%)", title_fg="#ffd9f2", title_border="#8a3f86",
 frame="#1f1528", paper="#120e17", paper_border="#5a3468", text="#e6dcec", muted="#9a86a8", me="#ff8ac8", peer="#8fd3ff",
 side_bg="#17111d", side_border="#4a2d55", group_bg="linear-gradient(180deg,#3a2145,#241530)", group_border="#6b3f78", group_fg="#f0b8e0",
 row_hover_bg="#2b1f36", row_hover_border="#5c3a6b", sel_bg="linear-gradient(90deg,#5a2458,#33193f)", sel_border="#d978b2", sel_fg="#ffe3f4",
 strip_bg="linear-gradient(180deg,#2f1d3b,#1f1429)", strip_border="#5a3468", strip_fg="#d7a6dc",
 input_bg="#17111d", input_border="#6b3f78",
 btn_bg="linear-gradient(180deg,#4a2a57,#2f1a3a)", btn_border="#8a4f96", btn_fg="#f6dff2",
 btn_primary_bg="linear-gradient(180deg,#d45fa6,#9c3f86)", btn_primary_border="#f08cc6", btn_primary_fg="#fff",
 menu_bg="#1d1526", menu_border="#6b3f78", menu_hl_bg="#a8468f", menu_hl_fg="#fff",
 tip_bg="#2a1a30", tip_fg="#ffd9f2", tip_border="#d978b2",
 thumb="linear-gradient(90deg,#3c294a,#573a69)", thumb_border="#754e8c", track="#120e17", code_bg="#0e0a12", code_border="#3c2b4a",
 icon="#d99ad0", focus="#ff8ac8", avatar_ring="#8a4f96", selection_bg="#5c2d5c", selection_fg="#fcebf7",
 me_name='"★葬愛灬@ME@ヤ"', peer_name='"☆冰泪代码祭·AI☆"', strip_label='"♪ 玫瑰花的葬礼"', glow="0 0 6px rgba(255,120,190,.3)", dash="solid", tbmid="#33173c", acc="#d978b2", group_prefix='"☆ "',
)
# 浅色：沿用备份柔粉（canvas #fefafe, chrome #f7e3f5, border #dfaddc, accent #b83280, toolbar #c2609d），补齐成同一套变量
ZANGAI_LIGHT = P(
 title_bg="linear-gradient(180deg,#e08cc0 0%,#c2609d 49%,#b25090 51%,#cb6da8 100%)", title_fg="#fff", title_border="#963f76",
 frame="#f7e3f5", paper="#fefafe", paper_border="#dfaddc", text="#2b1635", muted="#7a5a88", me="#b83280", peer="#4a6fc0",
 side_bg="#f7e3f5", side_border="#dfaddc", group_bg="linear-gradient(180deg,#fdeefb,#f0cdea)", group_border="#d9a0d2", group_fg="#7a2a68",
 row_hover_bg="#edd0eb", row_hover_border="#d49bd0", sel_bg="linear-gradient(180deg,#ffe6f3,#ffd0e8)", sel_border="#d48bc0", sel_fg="#5a1a48",
 strip_bg="linear-gradient(180deg,#fdf0fb,#f2d4ee)", strip_border="#dfaddc", strip_fg="#8a3a78",
 input_bg="#ffffff", input_border="#d49bd0",
 btn_bg="linear-gradient(180deg,#ffffff,#f5d6f0)", btn_border="#c07ab8", btn_fg="#4a1a40",
 btn_primary_bg="linear-gradient(180deg,#d9709f,#b83280)", btn_primary_border="#963f76", btn_primary_fg="#fff",
 menu_bg="#fffafe", menu_border="#d49bd0", menu_hl_bg="#b83280", menu_hl_fg="#fff",
 tip_bg="#fff5fb", tip_fg="#2b1635", tip_border="#c2609d",
 thumb="linear-gradient(90deg,#f0d2ec,#dba6d4)", thumb_border="#c58bbd", track="#faeaf8", code_bg="#faf2fa", code_border="#e3bbe0",
 icon="#b83280", focus="#e08cc0", avatar_ring="#c58bbd", selection_bg="#ffc2e4", selection_fg="#2b1635",
 me_name=ZANGAI_DARK['me-name'], peer_name=ZANGAI_DARK['peer-name'], strip_label=ZANGAI_DARK['strip-label'], glow="0 0 6px rgba(255,255,255,.35)", dash="solid", tbmid="#b0408a", acc="#b83280", group_prefix='"☆ "',
)
THEMES = {
 'qq2007-hualun': dict(name='QQ 2007 冰蓝 (Hualun · 浅/深)', dark=HUALUN_DARK, light=HUALUN_LIGHT, star=False),
 'qq2006-classic': dict(name='QQ 2006 珊瑚蓝 (浅/深)', dark=CLASSIC_DARK, light=CLASSIC_LIGHT, star=False),
 'qq-qzone-zangai': dict(name='QQ 空间·葬爱暗夜 (护眼柔紫)', dark=ZANGAI_DARK, light=ZANGAI_LIGHT, star=True),
}

