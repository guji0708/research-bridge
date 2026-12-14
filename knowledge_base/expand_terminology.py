"""
扩展术语映射表 56→150+ 条
在现有6个学科对基础上新增7个组，写入新JSONL文件
"""
import json, os

outdir = os.path.dirname(os.path.abspath(__file__)) + '/术语映射表'

# ── 新增分组 ──────────────────────────────────────

groups = {
    "map_material_energy.jsonl": [
        {"id":"MAP-060","src_term":"能带结构","src_field":"凝聚态物理/材料科学","target_term":"能级密度","target_field":"催化化学","relation":"概念类比","confidence":0.85,"explanation":"固体能带理论中的态密度DOS = 催化中的活性位点能级分布，都决定反应/传输效率"},
        {"id":"MAP-061","src_term":"缺陷工程","src_field":"材料科学","target_term":"掺杂调控","target_field":"半导体物理","relation":"机制同源","confidence":0.92,"explanation":"材料缺陷(空位/间隙/替换)=半导体掺杂(B/P)，都是通过引入杂质调控电/光/磁性能"},
        {"id":"MAP-062","src_term":"晶界","src_field":"材料科学","target_term":"界面态","target_field":"半导体器件","relation":"结构类比","confidence":0.83,"explanation":"多晶材料晶界=MOSFET栅介质界面态，都引入局域态和散射中心"},
        {"id":"MAP-063","src_term":"相变","src_field":"热力学/材料科学","target_term":"跃迁","target_field":"量子化学","relation":"数学同源","confidence":0.81,"explanation":"一级/二级相变(Landau理论)=量子跃迁(Fermi黄金规则)，都用序参量描述突变"},
        {"id":"MAP-064","src_term":"熵","src_field":"热力学","target_term":"信息熵","target_field":"信息论","relation":"概念来源","confidence":0.95,"explanation":"Shannon信息熵=热力学熵的统计诠释，Boltzmann H定理→Shannon H函数"},
        {"id":"MAP-065","src_term":"催化循环","src_field":"催化化学","target_term":"催化循环","target_field":"酶学","relation":"概念同构","confidence":0.93,"explanation":"非均相催化循环(吸附→反应→脱附)=酶催化循环(E+S→ES→E+P)"},
        {"id":"MAP-066","src_term":"光电转换","src_field":"光伏/材料","target_term":"光合作用","target_field":"植物生理学","relation":"功能类比","confidence":0.79,"explanation":"PN结光伏效应=光合作用光系统II，都是光子→电子→化学能转换"},
        {"id":"MAP-067","src_term":"超导能隙","src_field":"凝聚态物理","target_term":"HOMO-LUMO gap","target_field":"有机化学","relation":"概念类比","confidence":0.78,"explanation":"BCS超导能隙=分子前线轨道能隙，都决定体系的电子激发阈值"},
        {"id":"MAP-068","src_term":"扩散","src_field":"物理/材料","target_term":"渗透","target_field":"药学","relation":"机制同源","confidence":0.87,"explanation":"Fick扩散定律=药物透皮吸收(Fick第一定律)，同一方程描述不同体系"},
        {"id":"MAP-069","src_term":"微结构","src_field":"材料科学","target_term":"组织病理","target_field":"病理学","relation":"方法论类比","confidence":0.76,"explanation":"SEM/TEM观察材料微观组织=H&E染色观察组织病理形态，图像分析管线高度相似"},
        {"id":"MAP-070","src_term":"疲劳寿命","src_field":"机械工程/材料","target_term":"预后生存分析","target_field":"肿瘤学/医学统计","relation":"方法论类比","confidence":0.82,"explanation":"S-N曲线疲劳寿命预测=Kaplan-Meier生存曲线，Weibull分布→Cox比例风险模型"},
    ],

    "map_math_physics.jsonl": [
        {"id":"MAP-071","src_term":"傅里叶变换","src_field":"数学/调和分析","target_term":"衍射图样","target_field":"光学/晶体学","relation":"数学本源","confidence":0.97,"explanation":"Fraunhofer衍射=物函数的傅里叶变换，倒空间=频率域，XRD=晶体结构的FT"},
        {"id":"MAP-072","src_term":"特征值问题","src_field":"线性代数","target_term":"定态Schrödinger方程","target_field":"量子力学","relation":"数学本源","confidence":0.98,"explanation":"Schrödinger方程Hψ=Eψ=矩阵特征值问题，所有量子态=算符的特征向量"},
        {"id":"MAP-073","src_term":"流形","src_field":"微分几何","target_term":"状态空间","target_field":"控制理论","relation":"概念同构","confidence":0.84,"explanation":"微分流形上动力学=非线性控制的状态空间几何方法(Agrachev几何控制)"},
        {"id":"MAP-074","src_term":"群论","src_field":"抽象代数","target_term":"对称性分析","target_field":"晶体学/分子光谱","relation":"数学本源","confidence":0.96,"explanation":"点群/空间群=群表示论直接应用，IR/Raman活性的选择定则由特征标表决定"},
        {"id":"MAP-075","src_term":"拓扑不变量","src_field":"代数拓扑","target_term":"拓扑绝缘体","target_field":"凝聚态物理","relation":"概念来源","confidence":0.94,"explanation":"Chern number/TKNN不变量=Gauss-Bonnet定理的物理实现，拓扑→量子Hall效应"},
        {"id":"MAP-076","src_term":"蒙特卡罗方法","src_field":"计算数学/统计","target_term":"路径积分","target_field":"量子场论","relation":"方法论同源","confidence":0.89,"explanation":"Metropolis-Hastings MCMC=格点QCD的路径积分采样，同一随机采样框架"},
        {"id":"MAP-077","src_term":"偏微分方程","src_field":"数学分析","target_term":"流体动力学","target_field":"航空航天/气象","relation":"数学本源","confidence":0.91,"explanation":"Navier-Stokes方程=Euler方程+粘性项，湍流→数学Clay千禧年七大难题"},
        {"id":"MAP-078","src_term":"随机过程","src_field":"概率论","target_term":"布朗运动","target_field":"软物质物理/金融","relation":"数学本源","confidence":0.93,"explanation":"Wiener过程→胶体粒子的随机行走→股票价格的几何布朗运动(Black-Scholes)"},
        {"id":"MAP-079","src_term":"图论","src_field":"离散数学","target_term":"化学反应网络","target_field":"系统生物学","relation":"方法论类比","confidence":0.86,"explanation":"有向图的强连通分量=代谢网络的自催化闭合回路(autocatalytic sets)"},
        {"id":"MAP-080","src_term":"信息瓶颈","src_field":"信息论","target_term":"表征学习","target_field":"深度学习","relation":"理论指导","confidence":0.88,"explanation":"Tishby信息瓶颈理论=深度网络逐层压缩互信息→最优表征，理论与工程的桥梁"},
    ],

    "map_ai_cogsci.jsonl": [
        {"id":"MAP-081","src_term":"注意力机制","src_field":"深度学习","target_term":"选择性注意","target_field":"认知心理学","relation":"概念来源","confidence":0.94,"explanation":"Transformer self-attention=Treisman特征整合理论的注意 spotlight模型"},
        {"id":"MAP-082","src_term":"对比学习","src_field":"深度学习","target_term":"分化泛化","target_field":"学习心理学","relation":"概念类比","confidence":0.79,"explanation":"SimCLR正负样本对比=知觉学习中的分化(辨微)→泛化(迁移)过程"},
        {"id":"MAP-083","src_term":"记忆网络","src_field":"NLP/AI","target_term":"情景记忆","target_field":"认知神经科学","relation":"概念来源","confidence":0.85,"explanation":"Neural Turing Machine的外存=海马体情景记忆，快速绑定→慢速皮层巩固"},
        {"id":"MAP-084","src_term":"好奇心驱动探索","src_field":"强化学习","target_term":"内在动机","target_field":"发展心理学","relation":"概念来源","confidence":0.88,"explanation":"RL intrinsic reward=Deci&Ryan自我决定理论，信息增益→学习的内在奖赏"},
        {"id":"MAP-085","src_term":"灾难性遗忘","src_field":"持续学习/增量学习","target_term":"前摄/倒摄干扰","target_field":"认知心理学","relation":"概念类比","confidence":0.84,"explanation":"神经网络遗忘旧任务=人类记忆的干扰理论(新旧知识相互覆盖)"},
        {"id":"MAP-086","src_term":"零样本学习","src_field":"计算机视觉","target_term":"类比推理","target_field":"认知科学","relation":"概念类比","confidence":0.81,"explanation":"zero-shot从属性推新类=人类类比思维(A:B::C:D)的结构映射理论(Gentner)"},
        {"id":"MAP-087","src_term":"世界模型","src_field":"RL/具身AI","target_term":"心理模拟","target_field":"认知科学","relation":"概念同构","confidence":0.87,"explanation":"Dreamer世界模型=心理旋转/心理漫游，内部生成式模型预测行动后果"},
        {"id":"MAP-088","src_term":"风格迁移","src_field":"计算机视觉","target_term":"具身认知","target_field":"认知哲学","relation":"概念类比","confidence":0.72,"explanation":"CycleGAN风格迁移=知觉-行动耦合，内容与风格的分离与具身认知表征观"},
    ],

    "map_chem_pharma.jsonl": [
        {"id":"MAP-089","src_term":"QSAR","src_field":"计算化学","target_term":"结构-活性关系","target_field":"药物化学","relation":"概念同构","confidence":0.96,"explanation":"定量构效关系QSAR=药物设计的核心方法，从分子描述符预测生物活性"},
        {"id":"MAP-090","src_term":"分子对接","src_field":"计算化学","target_term":"药物筛选","target_field":"药理学","relation":"方法同源","confidence":0.95,"explanation":"AutoDock Vina分子对接=虚拟筛选(VS)，锁钥假说→打分函数→先导化合物"},
        {"id":"MAP-091","src_term":"释放曲线","src_field":"高分子化学","target_term":"药代动力学","target_field":"药学","relation":"机制类比","confidence":0.83,"explanation":"聚合物降解控释=PK模型(一室/二室)，Higuchi方程=扩散-溶出耦合"},
        {"id":"MAP-092","src_term":"点击化学","src_field":"有机合成","target_term":"生物正交反应","target_field":"化学生物学","relation":"概念来源","confidence":0.91,"explanation":"Sharpless点击化学=生物正交化学(Bertozzi)，CuAAC→SPAAC(活细胞内不干扰)"},
        {"id":"MAP-093","src_term":"配位化学","src_field":"无机化学","target_term":"金属药物","target_field":"药物化学","relation":"方法同源","confidence":0.9,"explanation":"顺铂Pt(II)配位→DNA交联→凋亡，配位化学直接指导金属抗癌药设计"},
        {"id":"MAP-094","src_term":"分子印迹","src_field":"高分子化学","target_term":"抗体模拟","target_field":"免疫学","relation":"功能类比","confidence":0.82,"explanation":"分子印迹聚合物(MIP)=人工抗体/塑料抗体，模板→功能单体→交联→洗脱"},
        {"id":"MAP-095","src_term":"手性","src_field":"有机化学","target_term":"对映体选择性","target_field":"药理学","relation":"概念同构","confidence":0.93,"explanation":"手性中心R/S=药物对映体Eutomer/Distomer，反应停悲剧→FDA手性药物指南"},
        {"id":"MAP-096","src_term":"PROTAC","src_field":"化学生物学","target_term":"靶向蛋白降解","target_field":"药物化学","relation":"概念同构","confidence":0.94,"explanation":"PROTAC劫持E3泛素连接酶=双功能分子=事件驱动药理学(event-driven pharmacology)"},
    ],

    "map_neuro_engineering.jsonl": [
        {"id":"MAP-097","src_term":"脉冲神经网络","src_field":"神经形态计算","target_term":"动作电位","target_field":"神经电生理","relation":"概念来源","confidence":0.93,"explanation":"SNN的LIF模型=Hodgkin-Huxley神经元模型简化版，时间编码=发放率编码"},
        {"id":"MAP-098","src_term":"储备池计算","src_field":"机器学习","target_term":"微柱","target_field":"皮层神经科学","relation":"概念类比","confidence":0.77,"explanation":"Echo State Network的储备池=皮层微柱的循环连接，高维非线性投影→线性读出"},
        {"id":"MAP-099","src_term":"脑机接口","src_field":"神经工程","target_term":"神经解码","target_field":"计算神经科学","relation":"概念同构","confidence":0.92,"explanation":"BCI运动想象分类=群体向量算法(PVA)/卡尔曼滤波解码运动皮层发放"},
        {"id":"MAP-100","src_term":"深度脑刺激","src_field":"神经调控","target_term":"闭环控制","target_field":"控制工程","relation":"方法论类比","confidence":0.86,"explanation":"DBS闭环调节=过程控制PID回路，LFP反馈→刺激参数自适应调整"},
        {"id":"MAP-101","src_term":"方向选择性","src_field":"视觉神经科学","target_term":"光流","target_field":"计算机视觉","relation":"概念来源","confidence":0.9,"explanation":"Hubel&Wiesel V1方向选择性细胞=Horn-Schunck光流算法，运动检测的共同原理"},
        {"id":"MAP-102","src_term":"位置细胞","src_field":"海马神经科学","target_term":"SLAM","target_field":"机器人学","relation":"概念来源","confidence":0.88,"explanation":"位置细胞+网格细胞(O'Keefe+Moser)=RatSLAM/NeuroSLAM，认知地图→机器人导航"},
        {"id":"MAP-103","src_term":"奖励预测误差","src_field":"多巴胺神经科学","target_term":"TD误差","target_field":"强化学习","relation":"概念同构","confidence":0.97,"explanation":"Schultz多巴胺发放=TD-learning δ(t)=r+γV(s′)-V(s)，AI最惊艳的神经科学发现"},
        {"id":"MAP-104","src_term":"默认模式网络","src_field":"fMRI/认知神经","target_term":"潜在状态空间模型","target_field":"机器学习","relation":"概念类比","confidence":0.74,"explanation":"DMN自发性活动=VAE的潜在空间采样，静息态→内部生成模型的先验采样"},
    ],

    "map_ecology_ai.jsonl": [
        {"id":"MAP-105","src_term":"生态位","src_field":"生态学","target_term":"特征空间分化","target_field":"机器学习/集成学习","relation":"概念类比","confidence":0.79,"explanation":"物种生态位分化(competitive exclusion)=集成学习中弱分类器的特征空间分化+多样性"},
        {"id":"MAP-106","src_term":"协同进化","src_field":"进化生物学","target_term":"对抗训练","target_field":"深度学习/安全","relation":"机制类比","confidence":0.86,"explanation":"宿主-病原体军备竞赛=GAN/对抗训练，红皇后假说=minimax鞍点博弈"},
        {"id":"MAP-107","src_term":"食物网","src_field":"生态学","target_term":"错误反向传播","target_field":"深度学习","relation":"结构类比","confidence":0.73,"explanation":"食物网能量流动(营养级联)=计算图梯度流动(链式法则)，都是有向图上的流"},
        {"id":"MAP-108","src_term":"群体智能","src_field":"动物行为/生态","target_term":"联邦学习","target_field":"分布式AI","relation":"概念类比","confidence":0.82,"explanation":"蚂蚁信息素/蜜蜂摇摆舞=联邦平均FedAvg，个体局部信息→群体最优决策"},
        {"id":"MAP-109","src_term":"恢复力/韧性","src_field":"生态系统","target_term":"鲁棒性","target_field":"AI安全/系统工程","relation":"概念类比","confidence":0.84,"explanation":"生态系统扰动后恢复稳定=神经网络对抗扰动/adversarial robustness，同一数学框架"},
        {"id":"MAP-110","src_term":"入侵物种","src_field":"生态学","target_term":"后门攻击","target_field":"AI安全","relation":"概念类比","confidence":0.76,"explanation":"外来物种→生态系统=Sleeper Agent→模型供应链，潜伏→触发→破坏"},
    ],

    "map_economics_physics.jsonl": [
        {"id":"MAP-111","src_term":"供需均衡","src_field":"经济学","target_term":"热平衡","target_field":"热力学","relation":"概念类比","confidence":0.81,"explanation":"Adam Smith看不见的手=热力学第二定律，市场均衡=自由能最小化的统计力学类比"},
        {"id":"MAP-112","src_term":"随机波动率","src_field":"金融数学","target_term":"湍流","target_field":"流体动力学","relation":"数学同源","confidence":0.83,"explanation":"Heston模型随机波动率=湍流速度脉动，都服从多尺度随机过程(Kolmogorov尺度律)"},
        {"id":"MAP-113","src_term":"幂律分布","src_field":"经济物理学","target_term":"临界现象","target_field":"统计物理","relation":"数学同源","confidence":0.9,"explanation":"Pareto财富分布=Ising模型临界指数，自组织临界性(Bak沙堆模型)→普遍性类"},
        {"id":"MAP-114","src_term":"网络外部性","src_field":"信息经济学","target_term":"相变","target_field":"统计物理","relation":"概念类比","confidence":0.78,"explanation":"技术采纳的临界质量=渗流阈值，Metcalfe定律→协同作用→二级相变曲线"},
        {"id":"MAP-115","src_term":"期权定价","src_field":"金融工程","target_term":"热传导方程","target_field":"数学物理","relation":"数学同源","confidence":0.95,"explanation":"Black-Scholes PDE=扩散方程(热传导方程解析解)，d1/d2→误差函数"},
        {"id":"MAP-116","src_term":"规模报酬","src_field":"微观经济学","target_term":"标度律","target_field":"复杂系统/物理","relation":"概念类比","confidence":0.8,"explanation":"生产函数Y=AK^αL^(1-α)=Kleiber代谢3/4定律=城市标度律，都服从幂律"},
    ],
}

# ── 写入 ──────────────────────────────────────────
for fname, entries in groups.items():
    path = os.path.join(outdir, fname)
    with open(path, 'w', encoding='utf-8') as f:
        for e in entries:
            f.write(json.dumps(e, ensure_ascii=False) + '\n')
    print(f"[OK] {fname}: {len(entries)} entries")

print(f"\nTotal new entries: {sum(len(v) for v in groups.values())}")
print("Done!")