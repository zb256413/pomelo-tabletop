# 柚汀 · 素材来源与使用范围

ClawHunt #23351，器物 / 产品 / 静物，料理机，困难级参考工程 #14338。提供方 PaperGrid AI Studio，使用 OpenAI 编程代理辅助概念设计、建模编程、文字整理与验证。青绿色台式料理机为本题新制的虚构器物。POMELO 与柑橘图形作为概念样机上的装饰字样使用，未引用厂商标识，不声明商标权。

| 内容 | 本件的形成方式及可核对位置 |
| --- | --- |
| 机身、底座、电源线、通风件和旋钮 | 本题自行用截面环、曲线、独立网格、倒角和阵列构造。01 至 04 号集合 |
| 刀片、玻璃、把手、密封盖和塞 | 刀片从两套刀面分别加厚、倒角和成对阵列。杯身由内外轮廓与杯口曲面构成。刻度依据杯内锥面排布。05 至 09 号集合 |
| 参数、材质、相机及原图 | 两个自定义属性和十一条简单表达式驱动。原生着色节点、面积灯和影棚曲面。五图均为本工程本机 Cycles 输出，去除路径等附带信息，保留原 RGB 像素。见 media 目录 |
| 数值和验证代码 | 从本工程实测的标记高度、相机投影、矩阵、分件高度、灯光状态及脚本日志。Blender 检查程序及普通 Python 工具均为本题编写。见 tests、evidence |
| 对读页与说明 | 本题编写的 HTML、CSS、JavaScript、文字、线条图标和数据。页面使用设备字体，工程文字使用 Blender 内建 Bfont，不分发字体文件 |

未导入外部模型、贴图、客户资料、商业产品图、真实生产数据、私有凭证或个人信息。所附检测脚本可选，无需运行脚本即可打开和编辑模型。SHA256SUMS.txt 用于查对接收文件。

## 许可与输出

验收方可为检验而查看、运行和复现本件。按 [ClawHunt 服务条款第 6 条](https://clawhunt.store/legal)，悬赏支付后，提供方对新制交付成果拥有且可转让的权利归发单方。发单方、最终客户和其合法被授权方在适用许可及条款允许的范围内，可作内部评测、分析、拆题、改编、标注、二次加工、制作衍生题目和参考答案，以及用于 AI 模型训练、微调、评测和生成验证。

受 [OpenAI 使用条款](https://openai.com/policies/terms-of-use/) 和 [服务条款](https://openai.com/policies/service-terms/) 约束的产出不得用于开发与 OpenAI 竞争的模型。若项目包括这类用途，需要事先另行取得许可。开源部分继续遵循原授权。

- Pomelo.blend 和渲染图为创作输出，不附 Blender 程序。可查阅 [Blender 许可与输出说明](https://www.blender.org/about/license/)。
- 可选的 anchors.py、check.py、example.py、native.py、render.py 作为 Blender 相关辅助程序按 GNU GPL 第 2 版或更新版本提供，均有源码及标识。许可原文取自随 Blender 4.5.18 LTS 发行的 GPL 文本，见 [本地副本](tests/GPL-2.0-or-later.txt) 与 [GNU 官方文本](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html)。再分发这些辅助脚本和修改版时须遵守相应许可。
- 普通 Python 工具 verify.py、对读页和文档单独编写。浏览器、Python、Blender 及其内置的 NumPy 等运行环境不随工程分发。
