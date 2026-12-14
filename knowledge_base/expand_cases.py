"""
扩展桥接案例库 20→30 个
新增10个跨学科突破案例，写入桥接案例库/
"""
import json, os

outdir = os.path.dirname(os.path.abspath(__file__)) + '/桥接案例库'

new_cases = [
    {
        "id": "case_021",
        "title": "光学镊子 — 从激光冷却到单分子操控",
        "from_fields": ["原子物理", "光学"],
        "to_field": "分子生物学/生物物理",
        "problem": "如何在不接触的情况下操控单个生物分子？",
        "source_discovery": "Ashkin(1970)发现聚焦激光束可俘获微粒—光镊原理(1986)。Chu/Cohen-Tannoudji/Phillips用激光冷却捕获原子获1997诺贝尔奖。",
        "key_cross_disciplinary_insight": "光子的动量传递=力的载体，聚焦激光形成三维势阱=无接触的'光手'。从冷却原子→操控细胞/单分子(DNA/马达蛋白)。",
        "transfer_mechanism": "物理原理→生物应用：光学散射力+梯度力→trap单个生物大分子→测力学性质(pN级力谱)。",
        "impact": "2018诺贝尔奖(Ashkin)。单分子生物物理由此诞生，直接测量kinesin步进力、DNA弹性、核糖体翻译力。",
        "lessons": "基础物理的技术发明往往在完全不同的领域产生最大影响。",
        "key_papers": ["Ashkin PRL 1986", "Svoboda & Block Annu Rev 1994", "Bustamante Science 2003"],
        "tags": ["光学", "单分子", "力谱", "诺贝尔奖"]
    },
    {
        "id": "case_022",
        "title": "图神经网络 — 从有机化学到药物性质预测",
        "from_fields": ["图论", "深度学习"],
        "to_field": "药物化学/计算化学",
        "problem": "如何用分子结构直接预测其理化性质和生物活性？",
        "source_discovery": "GNN(Merkwirth 2005, Scarselli 2009)将深度学习推广到图结构数据。Duvenaud(2015)提出分子图上的神经指纹(neural fingerprint)。",
        "key_cross_disciplinary_insight": "分子=原子节点+化学键边的图，GNN消息传递=原子间电子效应/空间效应的归纳偏置。分子图的同构不变性=GNN的置换不变性。",
        "transfer_mechanism": "图论算法→分子表示：分子图→GNN消息传递→分子指纹向量→性质预测(溶解度/毒性/活性)。",
        "impact": "MIT的chemprop(GNN QSAR)广泛使用。AlphaFold也用GNN处理蛋白质图。MIT与多家药企合作用于ADMET预测。",
        "lessons": "适合问题结构的归纳偏置比大数据更重要：GNN的图不变性天然适合化学。",
        "key_papers": ["Duvenaud NIPS 2015", "Gilmer ICML 2017(MPNN)", "Yang J Chem Inf Model 2019(chemprop)"],
        "tags": ["GNN", "药物发现", "QSAR", "分子图"]
    },
    {
        "id": "case_023",
        "title": "网络药理学 — 从图论到多靶点药物设计",
        "from_fields": ["网络科学", "系统生物学"],
        "to_field": "药理学/药物设计",
        "problem": "如何从'一个靶点一个药'升级到系统地理解药物多靶点网络效应？",
        "source_discovery": "Barabasi(2007)提出'疾病模块'网络理论。Hopkins(2007)提出网络药理学，用系统生物学方法重新理解药物作用。",
        "key_cross_disciplinary_insight": "疾病不是单一基因故障而是子网络的扰动。药物=多靶点网络扰动器。图的度中心性/介数中心性→靶点关键性排序。",
        "transfer_mechanism": "图论→药理学：蛋白相互作用网络(PPI)→疾病模块识别→多靶点药物设计→蒲公英酮(Corynoxeine)多靶点抗AD。",
        "impact": "改变药物研发范式。FDA已批准多个多靶点药物。中医药现代化(多组分多靶点)由此获得现代科学语言。",
        "lessons": "还原论的局限需要网络思维来突破—这是跨学科方法论的深层革命。",
        "key_papers": ["Hopkins Nat Chem Biol 2008", "Barabasi Nat Rev Genet 2011", "Li Brief Bioinform 2017"],
        "tags": ["网络药理学", "多靶点", "系统生物学", "图论"]
    },
    {
        "id": "case_024",
        "title": "受激拉曼散射显微镜 — 从非线性光学到无标记病理",
        "from_fields": ["非线性光学", "激光物理"],
        "to_field": "病理学/肿瘤诊断",
        "problem": "如何在不染色/不切片的情况下看到组织中的化学成分分布？",
        "source_discovery": "受激拉曼散射(SRS,1962,Woodbury)是受激的非线性拉曼效应。Sunney Xie组(2008)将SRS发展为高速振动光谱显微镜。",
        "key_cross_disciplinary_insight": "分子振动频率=化学键指纹，SRS选择性增强特定振动模式=无标记化学成像。100×快于自发拉曼。",
        "transfer_mechanism": "物理光学→医学诊断：CH2(脂质)拉曼峰→髓鞘成像→术中肿瘤边界检测→免冷冻切片的实时病理。",
        "impact": "哈佛/北大团队推进临床转化。术中脑肿瘤边界检测(临床试验阶段)。不需切片和染色即可看到肿瘤浸润边界。",
        "lessons": "非线性光学的最快应用不在通信而在医学—颠覆性的跨学科应用往往出人意料。",
        "key_papers": ["Freudiger Science 2008", "Ji Sci Transl Med 2013", "Lu Cancer Res 2015"],
        "tags": ["拉曼", "无标记成像", "术中诊断", "非线性光学"]
    },
    {
        "id": "case_025",
        "title": "几何深度学习 — 从微分几何到蛋白质界面预测",
        "from_fields": ["微分几何", "图神经网络"],
        "to_field": "结构生物学/蛋白质设计",
        "problem": "如何让神经网络理解蛋白质三维结构中的几何关系（旋转/平移不变性）？",
        "source_discovery": "SE(3)-等变网络(Thomas 2018, Tensor Field Networks)用球谐函数和张量积实现三维旋转等变性。Gainza(2020)将几何深度学习用于蛋白质表面指纹(dMaSIF)。",
        "key_cross_disciplinary_insight": "蛋白质表面局部几何=黎曼流形的离散版本。测地距离/曲率→化学互补性。Riemannian manifold→离散曲面→图上的曲面卷积。",
        "transfer_mechanism": "微分几何→蛋白质设计：曲面补丁→化学+几何特征→SE(3)不变描述子→结合界面预测→de novo binder设计。",
        "impact": "EPFL/Lausanne团队用此方法设计了新冠Spike蛋白的新型binder。Baker Lab(RFdiffusion)用几何扩散模型做蛋白质设计。",
        "lessons": "当数据结构是几何的(3D蛋白)，你的模型也应该尊重那个几何(SE(3)等变性)——这是现代AI设计的核心法则。",
        "key_papers": ["Gainza Nat Methods 2020(dMaSIF)", "Thomas NeurIPS 2018(TFN)", "Watson Nature 2023(RFdiffusion)"],
        "tags": ["几何深度学习", "SE(3)", "蛋白质设计", "微分几何"]
    },
    {
        "id": "case_026",
        "title": "量子传感 — 从NV色心到单神经元磁信号探测",
        "from_fields": ["量子信息", "凝聚态物理"],
        "to_field": "神经科学",
        "problem": "如何以非侵入方式检测单个神经元动作电位的微弱磁场（~nT级）？",
        "source_discovery": "金刚石NV色心(Gruber 1997)的基态自旋可光初始化+光读出，且室温下相干时间长。Taylor(2008)提出NV磁力计。",
        "key_cross_disciplinary_insight": "单自旋量子比特对外部磁场极度敏感。NV色心→nT甚至pT级磁场传感。神经元动作电位产生~1nT磁场→刚好在NV磁力计探测范围。",
        "transfer_mechanism": "量子物理→神经科学：金刚石NV纳米探针→靠近神经元→光探测磁共振(ODMR)→读出自旋进动频率漂移→反推神经元磁场→重构发放模式。",
        "impact": "哈佛/中科大/中科院微系统所推进中。已实现培养神经元网络的NV磁成像。理论上可以达到单突触分辨率的无创神经活动记录。",
        "lessons": "量子技术最激动人心的应用往往不在量子计算本身，而在作为精密传感器赋能其他学科。",
        "key_papers": ["Taylor Nat Phys 2008", "Le Sage Nature 2013", "Barry Rev Mod Phys 2020"],
        "tags": ["量子传感", "NV色心", "神经磁信号", "精密测量"]
    },
    {
        "id": "case_027",
        "title": "语言模型发现新抗生素 — 从NLP到抗耐药菌",
        "from_fields": ["自然语言处理", "蛋白质语言模型"],
        "to_field": "抗生素发现/微生物学",
        "problem": "抗生素耐药性(AMR)是WHO十大健康威胁，如何加速发现全新结构类别的抗生素？",
        "source_discovery": "蛋白质语言模型(ESM/Rives 2019)在数十亿蛋白质序列上训练，学会氨基酸'语法'。Collins组(Stokes 2020)用NLP方法挖掘抗菌肽。",
        "key_cross_disciplinary_insight": "蛋白质序列→氨基酸词表→NLP语言模型预训练→表征空间包含抗菌活性'语义'。抗菌肽→表征空间中的特定聚类→分类器筛选→实验验证→Halicin(全新结构抗生素)。",
        "transfer_mechanism": "NLP→抗生素挖掘：大蛋白质语言模型→肽段表征→抗菌活性分类器→in silico筛选→合成→MIC测试→发现结构全新的抗生素。",
        "impact": "Cell 2020(Halicin)被引5000+。2023年同一团队用蛋白质语言模型发现Abaucin(鲍曼不动杆菌特异性)，精准窄谱。",
        "lessons": "基础模型的表征学到的远多于我们显式教它的——跨学科利用这些隐藏知识是最前沿的创新范式。",
        "key_papers": ["Stokes Cell 2020", "Liu Nature Chem Biol 2023(Abaucin)", "Rives PNAS 2021(ESM)"],
        "tags": ["蛋白质语言模型", "抗生素", "NLP", "AMR"]
    },
    {
        "id": "case_028",
        "title": "数字孪生心脏 — 从计算流体力学到个性化手术规划",
        "from_fields": ["计算流体力学", "有限元分析"],
        "to_field": "心脏外科/介入心脏病学",
        "problem": "如何在做手术前精确预测每个具体患者的手术效果？",
        "source_discovery": "Taylor(1999)首次用CFD模拟动脉血流。Trayanova组将有限元扩展到心脏电-力耦合全器官尺度。",
        "key_cross_disciplinary_insight": "心脏=电(激发)→力(收缩)→流(泵血)的多物理场耦合系统。FEM/CFD+MRI数据→个性化边界条件→bidomain方程+非线性材料模型→仿真预测。",
        "transfer_mechanism": "工程仿真→临床决策：患者MRI/CT→个性化心脏几何→组织属性(纤维方向/疤痕)+电生理模型→心室心动过速消融靶点预测→FDA已批准用于临床。",
        "impact": "FDA批准HeartFlow FFR-CT(冠脉血流), Trayanova VT消融预测系统。每年数万例VT消融入组使用。",
        "lessons": "工程学中的'先仿真后建造'范式移植到医学='先仿真后手术'—这种范式移植是跨学科的最高境界。",
        "key_papers": ["Trayanova Circ Res 2011", "Arevalo Nat Biomed Eng 2016", "Prakosa Nat Biomed Eng 2022"],
        "tags": ["数字孪生", "心脏建模", "CFD", "个性化医学"]
    },
    {
        "id": "case_029",
        "title": "结构DNA纳米技术 — 从Watson-Crick碱基对到纳米机器人",
        "from_fields": ["结构生物学", "DNA化学"],
        "to_field": "纳米制造/药物递送",
        "problem": "如何以原子精度自组装三维纳米结构？",
        "source_discovery": "Seeman(1982)提出DNA Holliday junction可编程。Rothemund(2006)的DNA折纸术(DNA Origami)实现任意二维图案。Douglas(2012)扩展到三维。",
        "key_cross_disciplinary_insight": "DNA碱基对的序列特异性结合=纳米精度的'智能乐高'——一组互补链像拉链一样精确配对。设计scaffold+数百条staple链→折叠成预设三维结构。",
        "transfer_mechanism": "分子生物学→纳米制造：DNA Origami→药物纳米载体(逻辑门控释放)→生物传感平台→纳米机器人(动态DNA walker)。",
        "impact": "DNA纳米机器人进入临床试验(免疫治疗)。DNA纳米孔测序(Oxford Nanopore)。DNA折纸疫苗平台(Irvine组)。",
        "lessons": "生命体的信息分子(DNA)同时也是最精密的纳米制造材料——'材料即信息'的终极范式。",
        "key_papers": ["Rothemund Nature 2006", "Douglas Nature 2009", "Li Nat Mater 2018(DNA nanorobot)"],
        "tags": ["DNA折纸", "纳米技术", "药物递送", "自组装"]
    },
    {
        "id": "case_030",
        "title": "物理信息神经网络(PINN) — 从微分方程到工业数字孪生",
        "from_fields": ["计算数学", "偏微分方程"],
        "to_field": "工业仿真/气候建模",
        "problem": "如何在没有大量标注数据的情况下，让神经网络学会遵守物理定律？",
        "source_discovery": "Raissi(2017)和Karniadakis(2019)提出PINN——在神经网络损失函数中直接嵌入物理定律(PDE)。",
        "key_cross_disciplinary_insight": "物理定律=先验知识=正则化项。PDE残差作为损失函数→NN学习到的解自动满足物理约束。无需大数据——纯PDE约束即可训练。",
        "transfer_mechanism": "计算数学→工业应用：Navier-Stokes方程+PINN→流场重建(从稀疏测量点)→工业流体仿真→地震波反演→血液动力学逆问题。",
        "impact": "NVIDIA SimNet/Modulus深度整合PINN做工业数字孪生(Ansys+NN混合)。气候模型的参数化方案。核聚变等离子体控制。",
        "lessons": "当代AI最大的突破之一：将科学第一原理'烘焙'进学习框架——数据驱动+物理约束的混合范式。",
        "key_papers": ["Raissi Science 2019", "Karniadakis Nat Rev Phys 2021", "Lu SIAM Rev 2021(DeepXDE)"],
        "tags": ["PINN", "数字孪生", "PDE", "科学机器学习"]
    },
]

# ── 写入 ──
for c in new_cases:
    path = os.path.join(outdir, c['id'] + '.json')
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(c, f, ensure_ascii=False, indent=2)
    print(f"[OK] {c['id']}: {c['title']}")

print(f"\nTotal new cases: {len(new_cases)}")
print("Done!")