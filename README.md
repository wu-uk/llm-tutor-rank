# LLM Tutor Rank

**[浏览榜单](https://wu-uk.github.io/llm-tutor-rank/)** · [统计口径](https://wu-uk.github.io/llm-tutor-rank/#methods) · [反馈数据问题](https://github.com/wu-uk/llm-tutor-rank/issues)

LLM Tutor Rank 汇总了高校研究者在大模型厂商和模型研发机构公开论文中的合作记录。如果你在了解 AI 导师或课题组，可以从老师的名字出发，看看相关团队做过哪些项目，再点进原论文核对署名和机构。

## 数据覆盖

当前快照纳入 **680 份论文及技术报告**，涉及 **70 个模型研发机构或团队**。其中 **355 篇**有通过核对的共同署名记录，覆盖 **329 位高校教师**和 **1,619 对去重的教师–学生组合**。榜单可筛选厂商，也可点开教师姓名查看对应论文；本次补录见[数据更新记录](DATA-UPDATES.md)。

公开线索来自 [Hugging Face Papers](https://huggingface.co/papers)、[arXiv](https://arxiv.org/) 和[厂商论文目录](https://seed.bytedance.com/en/public_papers/)。榜单可按姓名、学校、厂商或模型名查找；点击教师姓名可查看计分论文及教职来源。抓取的模型发布和待核线索另见 [维护说明](MAINTAINING.md)，不计入榜单。

## 怎么读榜单

- **计分。** 在同一篇入选论文中，只计论文正式署名中具名、且教师和学生身份均可公开核实的组合。仅署团队名的报告保留收录，不根据附录贡献名单或推荐引用计个人分。两人跨论文、跨厂商重复出现只计一次；人数相同的教师并列。
- **覆盖。** 未上榜可能是项目未公开、论文未收录或署名未核实，不能据此判断一个课题组没有合作。榜单记录的是公开研究合作线索，不提供实习去向、录取概率或导师质量结论。
- **更新。** 计划每两小时检查一轮近期候选论文。待核线索不会出现在榜单上，通过来源和身份核对后才会影响排名。

## 查看数据与贡献

公开快照见 [`rank-data.js`](rank-data.js)。在仓库根目录运行 `python3 check.py` 可以核对已发布汇总和并列名次。若发现错配、机构信息有误或有遗漏的论文，欢迎[提交 Issue](https://github.com/wu-uk/llm-tutor-rank/issues/new)，附上论文链接及可公开核验的来源。

维护和部署说明见 [MAINTAINING.md](MAINTAINING.md)。




