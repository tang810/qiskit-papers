# 文献、补充材料、复现及QST材料检查

## 已完成的内容修改

参考文献由8条扩充到18条。新增10项经期刊页面或作者arXiv记录核查的代表性文献：Guéry-Odelin等的STA综述、Ruschhaupt等的敏感性最小化、Lu等的含噪搬运、Green等的滤波函数、Li与Khaneja的集合控制、Glaser等的量子最优控制综述、Motzoi等的快时间变化控制、Hincks等的硬件失真建模、Riviello等的受约束优化、Whitty等的增强STA及高斯阱应用。参考文献按正文首次引用顺序排列，新增检查防止缺引、重复及顺序回退。

Introduction重写为：已有STA和敏感性分析→集合与硬件约束控制→有限深高斯搬运→本文的条件性策略选择问题。明确二阶对称风险展开本身是标准方法，集合优化与一阶执行器逆补偿也不是本文新发明。具体贡献限定为受约束可行候选库中的名义代价／总深度敏感度权衡、高阶符号裕度及失效识别、完整高斯风险和目标达标评估、三个选定新任务的局部预测验证。与噪声谱滤波、谐振消激发和波形构造分别区分，不宣称“首次”。

正式补充材料移除7张历史／外部审计图（fig2、3、4、5、6、9、11），保留2张当前相关补充图。原说明完整归档在docs/research_history/excluded_historical_supplement.tex，图文件和旧计算记录仍保留在代码资料中。数学推导、逐点收敛、热态检查、完整配对数据、统计方法及预测验证不删减。

## 复现版本

整理为本地版本v1.0.0-review，新增requirements-lock.txt、REPRODUCIBILITY.md、RELEASE_MANIFEST.json及构建／独立解压验证脚本。发布包包含源码、冻结基线与参数、原始结果、测试、表图生成及最终编辑层。它可从所附冻结基线复算当前修订，不声称从零重算全部历史外部研究。

```text
python -m pip install -r requirements-lock.txt
python experiments/reproduce_major_revision.py --check-only
python experiments/reproduce_major_revision.py
python experiments/reproduce_major_revision.py --fresh
```

后三种模式分别检查记录、续算当前修订、归档当前结果后从所附冻结基线重算。运行环境与边界条件详见REPRODUCIBILITY.md。独立解压验证使用同一已安装运行环境，未声称重新部署一套全新环境。

Data and code availability已去掉“已公开／随稿已提供”的未经落实表述，写明本地版本未公开存储、没有公网URL或DOI，不添加占位网址。用户本轮表示没有仓库或发布账号；未执行公开发布。实际可访问地址、许可选择和公开下载验证仍须在投稿前落实。

## QST指南和版面

按2026-11-02查阅的官方说明核对：

- [QST期刊说明](https://publishingsupport.iopscience.iop.org/journals/quantum-science-technology/about-quantum-science-technology/)允许作者选择单匿名或双匿名评审，不能仅因作者信息空白就将当前版本宣称为合格匿名稿。
- [IOP文章结构指南](https://publishingsupport.iopscience.iop.org/questions/structure-and-format-of-your-journal-article/)用于核对题名、摘要、关键词、署名及声明。已添加5个关键词；摘要少于300词且不引用图表或文献。
- [IOP图件指南](https://publishingsupport.iopscience.iop.org/questions/figures-journal-articles/)建议最终尺寸字号8–12pt，并优先使用EPS/PDF。已重新导出当前6张主图及2张补充图，PNG在153mm版心下有效分辨率约583–594dpi，最小字号估计约8.1–8.2pt；另提供SVG及EPS。图1重新绘制为当前模型示意；无新增动力学结果。图5改为纵排三面板以保证可读性。矢量EPS中的热图栅格部分按600dpi导出，透明背景元素在EPS中为不透明呈现。
- 删除自行增加的期刊名与Research manuscript页眉，使用普通页码；官方iopjournal.cls保持原样。
- [IOP数据政策](https://publishingsupport.iopscience.iop.org/questions/research-data/)用于核对可用性声明，未虚构永久记录。

作者、单位、通讯邮箱、资助、利益冲突和贡献声明，用户本轮明确“先不填”。这些项目按要求暂缓，不代填“无资助”或“无利益冲突”。公开存储及真实署名仍是未完成的投稿项目，本轮不能将其列为已完成。

## 验收记录

12项测试通过，包括重复长句、文本生成链及单层幂等性、18条文献引用集合和首次引用顺序检查。两遍无PDF输出的排版日志检查，主稿与补充材料均无超宽、未定义引用或重复标签。桌面编辑器编译及独立解压验证另记结果。

最终验收：主稿和补充材料均已通过桌面编辑器编译；213文件发布包在独立临时目录解压后通过全部12项测试及结果审计，文件SHA256校验通过。未进行公网发布。
