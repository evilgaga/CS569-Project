"""Readable preparation inventory, separating handwritten measurements from LLM results."""
import workflow as w

def main():
    w.verify();s=w.read(w.HERE/'calibration/summary.json');offline=w.read(w.HERE/'offline_validation.json')
    assert offline['status']=='pass'
    lines=['# 下一轮实验准备包（v7）','','状态：设计、材料格式、配对调度、正确性与本地反事实参照已准备；**v7真实LLM实验尚未运行**。所有旧正式结果保持不变。','','## 实验拆分','','|实验|对照|主要问题|状态|','|---|---|---|---|','|A|继续思考A0 / 类比A1 / 等价直接提示A2|同一初始集合后能否补充遗漏的正确高效策略|20个配对block已调度，真实来源与目标输出待运行|','|B|直接表述B0 / 类比表述B1|固定候选与实现时是否选得更好|40份选择请求已准备，人工配对材料待语义审核|','|C|相同总美元上限的完整流水线|包含来源成本后是否仍优于直接多策略规划|仅设计，未启动，不与A/B混同|','','A每task10块，共20份共享初始输出及60份追加分支，最多240个代码候选；B共40次选择。来源准备20包、每包3份，最多20次格式修复。预期140次模型调用（不含格式修复/网络重试）；所有调用继续受原项目累计10美元约束。代码候选不是独立统计试次，计时重复更不是模型样本。','','## 本地实测的固定参照（非LLM实验结果）','',f"{s['measurement_records']}份手写参照测量，{s['raw_timing_samples']}个原始计时样本；计时失败{s['timing_failures']}，内存失败{s['memory_failures']}。先独立正确性验证，再计时。每个输入族/规模5个固定独立输入，每输入预热1次并计时5次；下表为各输入计时中位数的中位数。",'','|任务|输入族|规模|各手写策略时间ms|1.10倍内策略|5%实用并列|','|---|---|---:|---|---|---|']
    for x in s['rows']:
        times='; '.join(k+'='+('pending' if v is None else f'{v/1e6:.5g}') for k,v in x['median_ns'].items());lines.append(f"|{x['task']}|{x['profile']}|{x['size']}|{times}|{', '.join(x['near_optimal_families'])}|{', '.join(x['practical_ties'])}|")
    lines+=['','最快只指这3个固定手写实现，不代表算法全局最优。候选排名及测量不进入来源或选择提示；真实候选代码必须另外测试和计时。参考候选/范围由旧探索结果启发，T10若始终为前沿最优，须保留为天花板结果。','','## 验收与尚待事项','','本地mock已覆盖三条配对分支、A1/A2同canonical条款、材料长度/缺条款拒绝、错误接口/返回值、输入修改、受限属性访问、选择越界、held-out与开发分离及配对统计。mock记录在mock目录，绝不计入结果。正式旧文件hash、预算ledger均未变化。','','下一步真实执行前：独立生成A的20个来源包（按任务依次），完成配对信息等价和来源质量审核，再冻结目标调用；B固定人工材料也需审核。API入口默认dry-run，未做v7真实调用验证。全部策略族/机制评分需盲化代码复核；A的自动族标签不作为主结论。正式样本量在pilot后另行冻结，N=10不是已证明足够的统计功效。','','## 文件与命令','']
    for label,p in [('完整协议',w.HERE/'PROTOCOL.md'),('配置',w.HERE/'config.json'),('运行说明',w.HERE/'README.md'),('固定调度',w.HERE/'schedule.json'),('本地校准',w.HERE/'calibration/summary.json'),('离线验收',w.HERE/'offline_validation.json'),('冻结清单',w.HERE/'preparation_manifest.json'),('人工评分表',w.HERE/'human_review_template.csv')]:lines.append(f'- [{label}]({p.as_posix()})')
    out=w.ROOT/'NEXT_EXPERIMENT_DESIGN_V7.md';out.write_text('\n'.join(lines)+'\n',encoding='utf-8');print(out)
if __name__=='__main__':main()
