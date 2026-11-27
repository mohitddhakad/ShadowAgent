"""
Generate complete 20-slide PowerPoint presentation for ShadowAgent Phase-2 Evaluation.
All slides styled with dark cybersecurity theme, complete technical depth, visual cards,
real code snippets, tables, architectures, and full speaker notes.
"""

import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_complete_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Theme Colors
    BG_COLOR = RGBColor(11, 19, 43)        # #0B132B Deep Dark Navy
    CARD_BG = RGBColor(20, 29, 53)         # #141D35 Slate Navy
    CARD_BORDER = RGBColor(46, 64, 94)     # #2E405E Steel Border
    ACCENT_CYAN = RGBColor(78, 205, 196)   # #4ECDC4 Teal / Cyan
    ACCENT_GREEN = RGBColor(106, 237, 153) # #6AED99 Mint Green
    ACCENT_RED = RGBColor(255, 107, 107)   # #FF6B6B Coral Red
    ACCENT_AMBER = RGBColor(255, 190, 11)  # #FFBE0B Amber
    TEXT_WHITE = RGBColor(240, 246, 252)   # #F0F6FC Crisp White
    TEXT_MUTED = RGBColor(154, 169, 189)   # #9AA9BD Soft Gray
    CODE_BG = RGBColor(14, 20, 36)         # #0E1424 Code Container Dark
    HEADER_ACCENT = RGBColor(30, 41, 59)

    def apply_bg(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_COLOR
        bg.line.fill.background()
        return bg

    def add_header(slide, title, category, slide_num):
        tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.35), Inches(11.733), Inches(0.85))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p0 = tf.paragraphs[0]
        p0.text = category.upper()
        p0.font.size = Pt(10)
        p0.font.bold = True
        p0.font.color.rgb = ACCENT_CYAN
        p0.font.name = "Segoe UI"

        p1 = tf.add_paragraph()
        p1.text = title
        p1.font.size = Pt(20)
        p1.font.bold = True
        p1.font.color.rgb = TEXT_WHITE
        p1.font.name = "Segoe UI"

        # Footer
        fb = slide.shapes.add_textbox(Inches(0.8), Inches(7.05), Inches(11.733), Inches(0.3))
        ftf = fb.text_frame
        ftf.word_wrap = True
        ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0
        pf = ftf.paragraphs[0]
        pf.text = f"ShadowAgent — B.Tech CSE Mini Project Phase-2 | Dept. of CSE, SIT Tumakuru                Slide {slide_num} of 20"
        pf.font.size = Pt(9)
        pf.font.color.rgb = TEXT_MUTED
        pf.font.name = "Segoe UI"

    def add_card(slide, left, top, width, height, title=None, border_color=CARD_BORDER, bg_color=CARD_BG):
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        shape.fill.solid()
        shape.fill.fore_color.rgb = bg_color
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1.2)
        
        if title:
            tb = slide.shapes.add_textbox(left + Inches(0.18), top + Inches(0.14), width - Inches(0.36), Inches(0.38))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
            p = tf.paragraphs[0]
            p.text = title
            p.font.size = Pt(12)
            p.font.bold = True
            p.font.color.rgb = ACCENT_CYAN
            p.font.name = "Segoe UI"
        return shape

    def add_table(slide, left, top, width, height, rows, cols, col_widths, headers, data):
        table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
        table = table_shape.table
        for idx, w in enumerate(col_widths):
            table.columns[idx].width = w

        for j, h in enumerate(headers):
            cell = table.cell(0, j)
            cell.text = h
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(26, 44, 76)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(10)
                p.font.bold = True
                p.font.color.rgb = ACCENT_CYAN
                p.font.name = "Segoe UI"

        for i, row in enumerate(data):
            row_bg = CARD_BG if i % 2 == 0 else RGBColor(16, 24, 44)
            for j, val in enumerate(row):
                cell = table.cell(i + 1, j)
                cell.text = str(val)
                cell.fill.solid()
                cell.fill.fore_color.rgb = row_bg
                for p in cell.text_frame.paragraphs:
                    p.font.size = Pt(9.5)
                    p.font.color.rgb = TEXT_WHITE
                    p.font.name = "Segoe UI"
        return table_shape

    def add_notes(slide, notes):
        ns = slide.notes_slide
        tf = ns.notes_text_frame
        tf.text = notes

    # =========================================================================
    # SLIDE 1: TITLE AND CANDIDATE DETAILS
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    apply_bg(s1)
    add_card(s1, Inches(0.8), Inches(0.8), Inches(11.733), Inches(5.9), border_color=ACCENT_CYAN)

    tb = s1.shapes.add_textbox(Inches(1.2), Inches(1.1), Inches(10.933), Inches(5.3))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "SIDDAGANGA INSTITUTE OF TECHNOLOGY, TUMAKURU"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = ACCENT_CYAN
    p.font.name = "Segoe UI"

    p_sub = tf.add_paragraph()
    p_sub.text = "Department of Computer Science and Engineering | Academic Year 2026–2027\nMini Project Phase-2 Evaluation & Viva Voce Presentation"
    p_sub.font.size = Pt(11)
    p_sub.font.color.rgb = TEXT_MUTED
    p_sub.font.name = "Segoe UI"
    p_sub.space_after = Pt(16)

    p_t = tf.add_paragraph()
    p_t.text = "ShadowAgent: A Multi-Agent Reinforcement Learning Sandbox for Simulating Corporate Sabotage and Autonomous Defense"
    p_t.font.size = Pt(24)
    p_t.font.bold = True
    p_t.font.color.rgb = TEXT_WHITE
    p_t.font.name = "Segoe UI"
    p_t.space_after = Pt(18)

    p_c = tf.add_paragraph()
    p_c.text = (
        "Candidate Information:\n"
        "• Student Name: Mohit Dhakad               • Degree: B.Tech in Computer Science & Engineering\n"
        "• USN: [INSERT MY USN]                     • Department: Computer Science & Engineering\n"
        "• Project Guide: [INSERT GUIDE NAME], Assistant Professor, Dept. of CSE\n\n"
        "Repository & Deployment Endpoints:\n"
        "• GitHub Source: https://github.com/mohitddhakad/ShadowAgent\n"
        "• Live Frontend: https://shadowagent-one.vercel.app  |  Backend API: https://shadowagent.onrender.com\n"
        "• API Documentation (Swagger UI): https://shadowagent.onrender.com/docs"
    )
    p_c.font.size = Pt(11.5)
    p_c.font.color.rgb = TEXT_WHITE
    p_c.font.name = "Segoe UI"

    add_notes(s1,
        "Good morning respected members of the evaluation committee and project coordinators. "
        "I am Mohit Dhakad, presenting my B.Tech CSE Mini Project Phase-2 evaluation on 'ShadowAgent: A Multi-Agent "
        "Reinforcement Learning Sandbox for Simulating Corporate Sabotage and Autonomous Defense'. "
        "This project was developed under the guidance of [INSERT GUIDE NAME] at Siddaganga Institute of Technology. "
        "ShadowAgent investigates automated cyber defense using graph-based simulation, deterministic threat execution, "
        "and Gymnasium reinforcement learning interfaces. All frontend, backend, and database components are fully deployed "
        "and accessible online at the links shown.\n\n"
        "Viva Preparation Point: Why is this project relevant to CSE?\n"
        "Suggested Answer: It bridges systems engineering, distributed database persistence, graph theory via NetworkX, and "
        "reinforcement learning (PPO) to model adversarial cyber interactions without risking production network infrastructure."
    )

    # =========================================================================
    # SLIDE 2: INTRODUCTION AND MOTIVATION
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    apply_bg(s2)
    add_header(s2, "Introduction, Industry Motivation & Cyber Defense Dilemma", "Project Foundation", 2)

    # Three pillars
    c1 = add_card(s2, Inches(0.8), Inches(1.4), Inches(3.6), Inches(4.3), "1. The Enterprise Defense Dilemma")
    tb1 = s2.shapes.add_textbox(Inches(0.95), Inches(1.85), Inches(3.3), Inches(3.7))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    tf1.text = (
        "• The In-Production Testing Hazard:\n"
        "Organizations cannot safely test invasive automated containment (e.g. killing identity sessions or isolating database clusters) during active corporate operations.\n\n"
        "• Static Playbook Brittleness:\n"
        "Pre-scripted SIEM response rules trigger severe operational friction and high false positives, leading to alert fatigue.\n\n"
        "• The Need for Repeatable Environments:\n"
        "Evaluating defensive efficacy requires deterministically replaying the exact same multi-stage cyberattack campaign."
    )
    for p in tf1.paragraphs:
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    c2 = add_card(s2, Inches(4.8), Inches(1.4), Inches(3.6), Inches(4.3), "2. Sequential Decisions via RL")
    tb2 = s2.shapes.add_textbox(Inches(4.95), Inches(1.85), Inches(3.3), Inches(3.7))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    tf2.text = (
        "• Beyond Classification:\n"
        "Cyber defense is not merely detecting a packet. It is a multi-step sequential Markov Decision Process (MDP) over time.\n\n"
        "• The Penalty Trade-off:\n"
        "Premature server isolation incurs a business penalty (-2.0), while delayed reaction leads to an uncontained breach (-10.0).\n\n"
        "• Autonomous Policy Optimization:\n"
        "Reinforcement learning trains agents to optimize cumulative rewards, selecting optimal mitigation timings."
    )
    for p in tf2.paragraphs:
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    c3 = add_card(s2, Inches(8.8), Inches(1.4), Inches(3.7), Inches(4.3), "3. ShadowAgent Scope Definition")
    tb3 = s2.shapes.add_textbox(Inches(8.95), Inches(1.85), Inches(3.4), Inches(3.7))
    tf3 = tb3.text_frame
    tf3.word_wrap = True
    tf3.text = (
        "• Implemented Core System:\n"
        "Deterministic multi-phase simulation engine, NetworkX 9-asset graph model, side-by-side comparison, Supabase persistence, React dashboard.\n\n"
        "• Experimental RL Foundation:\n"
        "Gymnasium CyberDefenseEnv with Box(11) state space, Discrete(6) actions, and PPO integration harness.\n\n"
        "• Strictly Educational Scope:\n"
        "All IP addresses, network assets, and attacks are synthetic abstractions. No live corporate scanning is performed."
    )
    for p in tf3.paragraphs:
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    # Bottom flow banner
    add_card(s2, Inches(0.8), Inches(5.9), Inches(11.733), Inches(0.95), border_color=ACCENT_CYAN, bg_color=CARD_BG)
    tb_flow = s2.shapes.add_textbox(Inches(1.0), Inches(5.95), Inches(11.333), Inches(0.85))
    tff = tb_flow.text_frame
    tff.word_wrap = True
    tff.text = "Simulation Pipeline Workflow:  [Abstract 9-Node Enterprise Network]  ──>  [Multi-Phase Red Team Attack]  ──>  [Rule-Based / Autonomous Blue Defense]  ──>  [Quantified Telemetry & Metrics]"
    for p in tff.paragraphs:
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = ACCENT_GREEN
        p.font.name = "Segoe UI"
        p.alignment = PP_ALIGN.CENTER

    add_notes(s2,
        "On this slide, I establish the foundational motivation for ShadowAgent. In security operations, "
        "SOC analysts face severe alert fatigue and struggle to test defensive responses without disrupting business continuity. "
        "Cyber defense is inherently a sequential decision problem: every defensive isolation has consequences. "
        "We clearly distinguish between our completed, deployed full-stack simulation platform and the experimental "
        "reinforcement learning module. ShadowAgent is completely self-contained and fictitious: it never interacts with "
        "real network hardware or live network traffic.\n\n"
        "Likely Viva Question: Why can't we just test defenses using traditional penetration testing?\n"
        "Suggested Answer: Penetration testing assesses point-in-time vulnerabilities by human ethical hackers. It cannot "
        "evaluate automated algorithmic incident-response policies under hundreds of deterministic, repeatable iterations."
    )

    # =========================================================================
    # SLIDE 3: LITERATURE SURVEY I: RL IN CYBERSECURITY
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    apply_bg(s3)
    add_header(s3, "Literature Survey I: Deep Reinforcement Learning for Cyber Defense", "State of the Art", 3)

    lit1_headers = ["Author & Venue", "Research Problem", "Core Methodology", "Key Contributions", "Identified Gap & Relevance"]
    lit1_data = [
        [
            "Nguyen & Reddi\n(IEEE TNNLS 2023)",
            "Dynamic cyber defense in multi-agent environments with evolving adversary attack vectors.",
            "Comprehensive survey of DRL architectures (DQN, DDPG, PPO) across cyber physical systems.",
            "Classified cyber MDP formulations; established taxonomy for security game-theoretic models.",
            "Lacks lightweight, visual sandboxes for rapid student and researcher strategy prototyping."
        ],
        [
            "Yang et al.\n(arXiv 2024)",
            "High false-alarm rates in high-throughput network intrusion detection systems (NIDS).",
            "Surveyed DRL-based feature selection and sequential anomaly classification algorithms.",
            "Demonstrated that continuous state representation significantly enhances detection accuracy.",
            "Focuses purely on passive packet classification rather than active network containment decisions."
        ],
        [
            "Tareq et al.\n(iJOE 2024)",
            "Detecting zero-day and multi-stage cyber threats across enterprise edge topologies.",
            "DRL agent trained on multi-attribute attack signatures to trigger dynamic mitigation actions.",
            "Demonstrated dynamic threshold tuning outperforming static rule-based threshold heuristics.",
            "Evaluated on static datasets (NSL-KDD); lacks dynamic multi-stage network topology feedback."
        ],
        [
            "Palmer et al.\n(arXiv 2023)",
            "Autonomous cyber defense agent decision-making under partial network observability.",
            "Extensive benchmark survey of autonomous agents deployed in defensive cyber environments.",
            "Established that PPO and Actor-Critic methods exhibit superior stability in discrete defense.",
            "Emphasized the severe shortage of reproducible, open-source defense benchmarking sandboxes."
        ]
    ]
    col_w = [Inches(2.1), Inches(2.2), Inches(2.4), Inches(2.5), Inches(2.533)]
    add_table(s3, Inches(0.8), Inches(1.4), Inches(11.733), Inches(5.3), 5, 5, col_w, lit1_headers, lit1_data)

    add_notes(s3,
        "Here we review four cornerstone papers on Deep Reinforcement Learning for cyber defense. "
        "Nguyen & Reddi (IEEE TNNLS 2023) established that cyber defense is fundamentally a Markov Decision Process, "
        "providing the theoretical foundation for our action-reward formulation. Yang et al. and Tareq et al. showed that "
        "while DRL excels at detecting anomalies, most existing works evaluate on static tabular datasets like NSL-KDD. "
        "Palmer et al. (2023) surveyed autonomous cyber defense and concluded that PPO is the most stable policy algorithm "
        "for discrete defensive action spaces. Crucially, they highlighted that reproducible, visual sandboxes are missing—which "
        "directly validates ShadowAgent's design objectives.\n\n"
        "Likely Viva Question: What is the primary takeaway from Palmer et al. regarding PPO?\n"
        "Suggested Answer: Palmer et al. demonstrated that PPO's clipped surrogate objective prevents catastrophic policy "
        "destabilization in defensive scenarios where early errors incur massive negative breach penalties."
    )

    # =========================================================================
    # SLIDE 4: LITERATURE SURVEY II: DEFENSIVE STRATEGIES & EVALUATION
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    apply_bg(s4)
    add_header(s4, "Literature Survey II: Defensive Strategy Benchmarking & Robustness", "State of the Art", 4)

    lit2_headers = ["Author & Venue", "Core Focus", "Proposed Technique", "Principal Findings", "Relevance to ShadowAgent"]
    lit2_data = [
        [
            "Jaber\n(IEEE SysCon 2024)",
            "Self-play RL in intrusion detection and active prevention systems (IDPS).",
            "Simultaneous co-training of Red and Blue teams via competitive game theory.",
            "Self-play forces Blue agents to discover countermeasures against lateral movement.",
            "Directly inspires ShadowAgent's two-agent architecture (adversarial attack vs. containment)."
        ],
        [
            "Purves et al.\n(Knowledge-Based Systems 2024)",
            "Autonomous cyber defense agent explainability and causal decision modeling.",
            "Causally aware RL agents utilizing directed causal network graphs for action selection.",
            "Demonstrated 28% reduction in unnecessary device isolations using causal graph models.",
            "Validates ShadowAgent's NetworkX directed graph representation and false-positive penalty terms."
        ],
        [
            "Chavali et al.\n(Computers & Security 2024)",
            "Alert prioritization and SOC analyst cognitive overload mitigation.",
            "Off-policy Actor-Critic DRL for ranking high-volume telemetry alerts in enterprise networks.",
            "Substantially reduced false-positive response actions through automated reinforcement.",
            "Informs ShadowAgent's security analytics and deterministic Blue Team sensitivity tuning."
        ],
        [
            "Merzouk et al.\n(Int. J. Inf. Sec. 2024)",
            "Adversarial robustness and evasion of DRL-based intrusion detectors.",
            "Evaluated perturbation attacks designed to trick DRL defensive agents into misclassification.",
            "Highlights that DRL agents overfit to specific attack distributions without seed variation.",
            "Directly justifies ShadowAgent's deterministic multi-seed experimentation and comparison suite."
        ]
    ]
    col_w2 = [Inches(2.1), Inches(2.2), Inches(2.4), Inches(2.5), Inches(2.533)]
    add_table(s4, Inches(0.8), Inches(1.4), Inches(11.733), Inches(5.3), 5, 5, col_w2, lit2_headers, lit2_data)

    add_notes(s4,
        "In this second literature module, we examine defensive strategy evaluation and robustness. "
        "Jaber (IEEE SysCon 2024) explored self-play RL, which confirms that modeling both attacker and defender "
        "is critical to realistic simulations. Purves et al. (2024) in Knowledge-Based Systems proved that representing "
        "enterprise networks as directed causal graphs dramatically cuts down erroneous isolations—this directly justifies "
        "our NetworkX graph topology. Chavali et al. addressed alert prioritization in SOCs, and Merzouk et al. proved that "
        "RL agents easily overfit if trained on single scenarios. This makes our deterministic seed-based comparison lab "
        "essential for valid scientific evaluation.\n\n"
        "Likely Viva Question: Why does Purves et al.'s work justify using a graph representation like NetworkX?\n"
        "Suggested Answer: Enterprise networks are non-Euclidean graphs of interconnected assets. A directed graph allows "
        "the simulation to model lateral traversal constraints: an attacker cannot compromise the database server without "
        "first pivoting through intermediate workstations or application servers."
    )

    # =========================================================================
    # SLIDE 5: LITERATURE SURVEY III: SIMULATION PLATFORMS & RESEARCH GAP
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    apply_bg(s5)
    add_header(s5, "Literature Survey III: Simulation Platforms & Research Gap Analysis", "Research Gap", 5)

    lit3_headers = ["Platform / Study", "Scope & Technology", "Key Capability", "Platform Limitation", "ShadowAgent Differentiation"]
    lit3_data = [
        [
            "CybORG (Standen et al., 2021)",
            "Complex Gym environment for autonomous cyber operations.",
            "High-fidelity emulation of host subnets and raw routing tables.",
            "Heavy setup overhead; steep learning curve; lacks lightweight web visualization.",
            "ShadowAgent provides instant zero-install browser visualization with full API backend."
        ],
        [
            "ID-RDRL (Ren et al., Sci Rep 2022)",
            "Feature selection and intrusion detection model.",
            "Reduced dimensional input for fast tabular classification.",
            "Lacks interactive network graph and sequential multi-phase attack progression.",
            "ShadowAgent implements explicit 4-phase cyber kill chain across 9 interconnected nodes."
        ],
        [
            "Dynamic Simulation (MDPI 2024)",
            "MITRE ATT&CK framework integrated with DRL.",
            "Standardized enterprise adversary tactics and techniques mapping.",
            "Enterprise-scale complexity; difficult to isolate individual defensive levers.",
            "ShadowAgent abstracts MITRE phases into measurable parameters (sensitivity, honeypots)."
        ],
        [
            "ARCS (Ren et al., App Sci 2025)",
            "Adaptive RL incident response strategy optimization.",
            "Optimizes dynamic response playbooks during active cyber incidents.",
            "Focuses purely on algorithmic convergence without persistence audit stores.",
            "ShadowAgent couples Gymnasium RL with a multi-tenant Supabase PostgreSQL audit store."
        ],
        [
            "MARL Survey (SciDirect 2025)",
            "Taxonomy of multi-agent RL across cyber domains.",
            "Categorized cooperative and competitive multi-agent frameworks.",
            "Noted that most platforms lack transparent, side-by-side baseline comparison.",
            "ShadowAgent offers a dedicated Defense Comparison Lab executing fixed-seed A/B tests."
        ]
    ]
    col_w3 = [Inches(2.1), Inches(2.1), Inches(2.3), Inches(2.6), Inches(2.633)]
    add_table(s5, Inches(0.8), Inches(1.35), Inches(11.733), Inches(4.3), 6, 5, col_w3, lit3_headers, lit3_data)

    # Formal Gap Callout Card
    add_card(s5, Inches(0.8), Inches(5.8), Inches(11.733), Inches(1.05), border_color=ACCENT_CYAN, bg_color=CARD_BG)
    tb_gap = s5.shapes.add_textbox(Inches(0.95), Inches(5.85), Inches(11.433), Inches(0.95))
    tfg = tb_gap.text_frame
    tfg.word_wrap = True
    p_gap = tfg.paragraphs[0]
    p_gap.text = "Identified Academic & Educational Research Gap:"
    p_gap.font.size = Pt(10)
    p_gap.font.bold = True
    p_gap.font.color.rgb = ACCENT_CYAN
    p_gap.font.name = "Segoe UI"
    p_gap_b = tfg.add_paragraph()
    p_gap_b.text = (
        "“A compact, visual, reproducible educational environment that combines abstract network modelling, configurable "
        "defensive simulations, side-by-side configuration comparison, historical analytics, and an experimental reinforcement-learning "
        "defense interface without the prohibitive deployment complexity of heavy cyber range emulators.”"
    )
    p_gap_b.font.size = Pt(10.5)
    p_gap_b.font.italic = True
    p_gap_b.font.color.rgb = TEXT_WHITE
    p_gap_b.font.name = "Segoe UI"

    add_notes(s5,
        "Slide 5 positions ShadowAgent against existing simulation platforms like CybORG and ARCS. "
        "CybORG is a respected cyber defense gym, but it requires significant compute resources, complex container setup, "
        "and offers no turnkey web UI for student laboratories. On the other end, models like ID-RDRL focus solely on "
        "static dataset classification. Our exact research gap is clearly articulated in the callout box: "
        "an accessible, browser-first, reproducible sandbox that unifies graph simulation, side-by-side comparative analysis, "
        "and a Gymnasium RL environment with relational audit persistence.\n\n"
        "Likely Viva Question: How does ShadowAgent differ from heavy cyber ranges like CybORG?\n"
        "Suggested Answer: CybORG emulates real OS virtual machines and raw routing protocols, making it resource-intensive. "
        "ShadowAgent operates at an abstract graph and Markov level, enabling instantaneous deterministic runs, side-by-side "
        "comparisons, and web-based telemetry visualization in milliseconds."
    )

    # =========================================================================
    # SLIDE 6: LIMITATIONS OF EXISTING APPROACHES & RESEARCH GAP
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    apply_bg(s6)
    add_header(s6, "Limitations of Existing Approaches & ShadowAgent's Solution", "Comparative Analysis", 6)

    comp_headers = ["Identified Industry & Research Limitation", "Detailed Technical Challenge", "ShadowAgent's Architectural Response"]
    comp_data = [
        [
            "Lack of Reproducibility & Seed Control",
            "Real attacks and stochastic simulators vary unpredictably across runs, preventing fair scientific evaluation of defensive parameter changes.",
            "Deterministic pseudo-random number generator (PRNG) seeded per run; identical seeds guarantee bit-for-bit event, telemetry, and metric replication."
        ],
        [
            "Difficulty Comparing Defensive Levers",
            "Security engineers cannot isolate the precise impact of enabling a honeypot or raising detection sensitivity against an identical attack vector.",
            "Dedicated Defense Comparison Lab: side-by-side execution of Baseline vs. Hardened configurations with automated delta computation."
        ],
        [
            "Operational Friction & False Isolations",
            "Many RL formulations focus exclusively on threat containment while ignoring the operational cost of quarantining critical business servers.",
            "Explicit reward penalty formulation (-2.0 for false isolations) that penalizes Blue Team agents for disrupting clean production assets."
        ],
        [
            "Steep Setup Overhead in Cyber Ranges",
            "Existing frameworks (CybORG, FARLAND) require multi-GB Docker environments, Linux networking configs, and complex dependencies.",
            "Lightweight cloud-native stack: FastAPI backend, Vite+React frontend, and Supabase cloud persistence accessible directly via standard web browsers."
        ],
        [
            "Opaque Decision Making & Metrics",
            "Many experimental platforms log raw scalar rewards without exposing step-by-step telemetry, timeline sequences, or node status transitions.",
            "Comprehensive Event Timeline logging agent, phase, timestamp, severity, and status for every Red/Blue interaction."
        ]
    ]
    col_wc = [Inches(3.2), Inches(4.2), Inches(4.333)]
    add_table(s6, Inches(0.8), Inches(1.4), Inches(11.733), Inches(5.3), 6, 3, col_wc, comp_headers, comp_data)

    add_notes(s6,
        "This slide presents a structured contrast between established industry challenges and ShadowAgent's solutions. "
        "Notice row 1: without seed determinism, you cannot prove that Defense A is mathematically better than Defense B, "
        "because the attack sequence itself was different. Row 3 is equally critical: in enterprise IT, isolating a server "
        "halts revenue. Our reward function explicitly penalizes premature quarantine. Finally, by providing full chronological "
        "event timelines and metrics, ShadowAgent makes autonomous defense decisions completely transparent and inspectable.\n\n"
        "Likely Viva Question: Why is false positive penalty crucial in reinforcement learning for cyber defense?\n"
        "Suggested Answer: If an agent is rewarded only for stopping attacks without false positive penalties, the optimal "
        "mathematical policy would simply be to isolate all 9 network nodes on step 1. That achieves 100% data protection "
        "but completely halts corporate operations."
    )

    # =========================================================================
    # SLIDE 7: PROBLEM STATEMENT, OBJECTIVES & SCOPE
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    apply_bg(s7)
    add_header(s7, "Problem Statement, Project Objectives & Research Scope", "Project Charter", 7)

    # Left: Problem Statement & Scope
    c_prob = add_card(s7, Inches(0.8), Inches(1.4), Inches(5.6), Inches(5.3), "Problem Statement & Project Scope")
    tb_p = s7.shapes.add_textbox(Inches(0.95), Inches(1.85), Inches(5.3), Inches(4.7))
    tf_p = tb_p.text_frame
    tf_p.word_wrap = True
    tf_p.text = (
        "Formal Problem Statement:\n"
        "“Evaluating defensive strategies in an enterprise-like network requires a repeatable, safe, and interpretable simulation environment in which defensive configurations, simulated attack events, and response outcomes can be rigorously compared without interacting with a live corporate network.”\n\n"
        "Project Scope Boundaries:\n"
        "• Educational & Experimental Sandbox: Strictly designed for university coursework, student labs, and research experimentation.\n"
        "• Abstract Graph Topology: 9 logical assets and 12 directed edges representing an enterprise subnet.\n"
        "• Fictional Simulation: Zero real-world packet injection, no credential theft, and no vulnerability exploitation.\n"
        "• Non-Production Claim: Does not claim ready-to-deploy enterprise autonomous defense."
    )
    for p in tf_p.paragraphs:
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    # Right: Specific Objectives
    c_obj = add_card(s7, Inches(6.8), Inches(1.4), Inches(5.733), Inches(5.3), "Key Project Objectives")
    tb_o = s7.shapes.add_textbox(Inches(6.95), Inches(1.85), Inches(5.4), Inches(4.7))
    tf_o = tb_o.text_frame
    tf_o.word_wrap = True
    tf_o.text = (
        "1. Abstract Enterprise Modeling (OBJ-1):\n"
        "Construct a realistic 9-node directed enterprise network graph with parameterized node risk scores and connectivity constraints.\n\n"
        "2. Deterministic Multi-Agent Simulation Engine (OBJ-2):\n"
        "Develop an asynchronous Python engine simulating a 4-phase cyber kill chain (Red Team) against parameterized Blue Team rules.\n\n"
        "3. Side-by-Side Defensive Benchmarking (OBJ-3):\n"
        "Implement a controlled comparison module executing Baseline vs. Hardened configurations under identical seeds (Seed 42).\n\n"
        "4. Telemetry Logging & PostgreSQL Persistence (OBJ-4):\n"
        "Design relational database schema in Supabase to persist run records, chronological events, and summary metrics.\n\n"
        "5. Gymnasium RL Defense Environment (OBJ-5):\n"
        "Formulate a Box(11) state space, Discrete(6) action space, and penalty-balanced reward function with Stable-Baselines3 PPO integration.\n\n"
        "6. Full-Stack Interactive Web Dashboard (OBJ-6):\n"
        "Deploy a responsive React+TypeScript UI on Vercel and FastAPI backend on Render with complete interactive visualizations."
    )
    for p in tf_o.paragraphs:
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    add_notes(s7,
        "This slide defines our project boundaries and engineering objectives. "
        "The problem statement clearly emphasizes repeatability and safety. Notice our six modular objectives: "
        "1) Abstract enterprise modeling via NetworkX; 2) Deterministic multi-phase simulation; "
        "3) Controlled side-by-side defense comparison; 4) PostgreSQL persistence with Supabase; "
        "5) Gymnasium RL defense formulation; and 6) Full-stack deployment on Vercel and Render. "
        "We also explicitly state what ShadowAgent is NOT: it is an educational simulator, not an offensive pen-testing tool.\n\n"
        "Likely Viva Question: What is the significance of having both OBJ-3 (Side-by-side comparison) and OBJ-5 (RL Environment)?\n"
        "Suggested Answer: OBJ-3 provides immediate deterministic comparison between heuristic configurations (e.g. enabling honeypots), "
        "while OBJ-5 establishes the rigorous Markov Decision Process foundation needed to train autonomous neural policies."
    )

    # =========================================================================
    # SLIDE 8: FUNCTIONAL REQUIREMENTS
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    apply_bg(s8)
    add_header(s8, "Functional Requirements & Codebase Verification Matrix", "Software Engineering", 8)

    fr_headers = ["Req ID", "Functional Requirement", "Detailed System Behavior", "Repository Implementation Path", "Status"]
    fr_data = [
        ["FR-01", "Overview Dashboard", "Display system health, active simulation metrics, and quick execution links.", "frontend/src/pages/Dashboard.tsx", "VERIFIED IMPLEMENTED"],
        ["FR-02", "Network Topology View", "Render interactive 9-node, 12-edge network graph with dynamic risk badges.", "backend/engine/network.py & Topology.tsx", "VERIFIED IMPLEMENTED"],
        ["FR-03", "Simulation Configuration", "Permit user tuning of seed, detection sensitivity, honeypots, and aggression.", "backend/engine/models.py (SimulationConfig)", "VERIFIED IMPLEMENTED"],
        ["FR-04", "Deterministic Run Execution", "Execute 4-phase simulation loop producing timestamped Red/Blue events.", "backend/engine/simulation.py (SimulationEngine)", "VERIFIED IMPLEMENTED"],
        ["FR-05", "Side-by-Side Comparison", "Execute dual simulation runs with identical seeds; display metric deltas.", "backend/main.py (/simulation/compare)", "VERIFIED IMPLEMENTED"],
        ["FR-06", "Event Timeline Logging", "Present chronological, color-coded security logs filtered by agent and phase.", "frontend/src/pages/Timeline.tsx", "VERIFIED IMPLEMENTED"],
        ["FR-07", "Historical Run Audit", "Retrieve and inspect up to 50 persisted simulation runs with full node states.", "backend/persistence/repository.py", "VERIFIED IMPLEMENTED"],
        ["FR-08", "Security Analytics", "Aggregate detection rates, containment percentages, and compromised trends.", "backend/main.py (/analytics)", "VERIFIED IMPLEMENTED"],
        ["FR-09", "RL Defense Specification", "Expose Box(11) observation, Discrete(6) action spaces, and reward rules.", "backend/rl/env.py (CyberDefenseEnv)", "VERIFIED IMPLEMENTED"],
        ["FR-10", "Supabase PostgreSQL Store", "Persist runs, nodes, and events with RLS policies and foreign keys.", "supabase/migrations/20261027000000.sql", "VERIFIED IMPLEMENTED"],
        ["FR-11", "Trained RL Model Artifact", "Train PPO neural policy to convergence and save verified weights archive.", "backend/rl/agent.py (train_ppo_agent)", "EXPERIMENTAL (Untrained)"]
    ]
    col_wfr = [Inches(1.0), Inches(2.3), Inches(3.8), Inches(2.8), Inches(1.833)]
    add_table(s8, Inches(0.8), Inches(1.4), Inches(11.733), Inches(5.3), 12, 5, col_wfr, fr_headers, fr_data)

    add_notes(s8,
        "Slide 8 presents our verified Functional Requirements traceability matrix. "
        "Every single requirement from FR-01 through FR-10 has been verified against actual files in our GitHub repository. "
        "For instance, FR-04 is driven by SimulationEngine in backend/engine/simulation.py, and FR-10 is implemented in our "
        "Supabase SQL migration. In accordance with strict academic integrity, we openly mark FR-11 as EXPERIMENTAL. "
        "The training pipeline code exists in backend/rl/agent.py, but the interface currently displays an Untrained Baseline "
        "pending extensive hyperparameter convergence.\n\n"
        "Likely Viva Question: Why do you mark the trained RL model as experimental while everything else is implemented?\n"
        "Suggested Answer: The Gymnasium environment, action-observation spaces, and Stable-Baselines3 training scripts are fully "
        "implemented and tested. However, training an RL policy to achieve high statistical generalization over hundreds of "
        "thousands of timesteps is currently ongoing, so we present baseline benchmark numbers rather than claiming a solved model."
    )

    # =========================================================================
    # SLIDE 9: NON-FUNCTIONAL, SOFTWARE & HARDWARE REQUIREMENTS
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    apply_bg(s9)
    add_header(s9, "Non-Functional Attributes, Technology Stack & System Specs", "System Specification", 9)

    # Left: Non-Functional Attributes
    c_nfr = add_card(s9, Inches(0.8), Inches(1.4), Inches(5.6), Inches(5.3), "Non-Functional Quality Attributes")
    tb_nf = s9.shapes.add_textbox(Inches(0.95), Inches(1.85), Inches(5.3), Inches(4.7))
    tf_nf = tb_nf.text_frame
    tf_nf.word_wrap = True
    tf_nf.text = (
        "• Reproducibility (NFR-01):\n"
        "Guaranteed deterministic repeatability using Python's Random(seed) and NumPy default_rng(seed). Same seed yields identical event sequences.\n\n"
        "• Execution Latency (NFR-02):\n"
        "In-memory simulation run completes in under 15 milliseconds on the backend, enabling real-time UI interactivity.\n\n"
        "• Fault-Tolerant Persistence (NFR-03):\n"
        "Graceful fallback architecture: if Supabase cloud credentials are unconfigured or network fails, repository seamlessly falls back to InMemoryRepository without crashing.\n\n"
        "• Security & Isolation (NFR-04):\n"
        "Database credentials reside strictly in server-side environment variables. Frontend has zero direct database credentials.\n\n"
        "• Cloud Cold-Start Reality:\n"
        "Hosted on Render free-tier: initial HTTP wake-up latency may take 30–50 seconds if instance is idle, after which responses are sub-second."
    )
    for p in tf_nf.paragraphs:
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    # Right: Technology Stack & Hardware Specs
    c_tech = add_card(s9, Inches(6.8), Inches(1.4), Inches(5.733), Inches(5.3), "Technology Stack & Hardware Specifications")
    tb_tc = s9.shapes.add_textbox(Inches(6.95), Inches(1.85), Inches(5.4), Inches(4.7))
    tf_tc = tb_tc.text_frame
    tf_tc.word_wrap = True
    tf_tc.text = (
        "Tiered Software Technology Stack:\n"
        "• Presentation Layer: React 18, TypeScript, Vite, TailwindCSS, Lucide-React\n"
        "• Application API: Python 3.11+, FastAPI, Pydantic v2, Uvicorn (ASGI)\n"
        "• Graph Engine: NetworkX (Directed Graph Digraph)\n"
        "• RL Framework: Gymnasium (Farama Foundation), Stable-Baselines3, NumPy\n"
        "• Persistence Layer: Supabase Cloud PostgreSQL with Row Level Security\n"
        "• Hosting: Vercel (Edge Frontend), Render (Cloud Backend Web Service)\n\n"
        "Recommended Development Hardware Specs:\n"
        "• Processor: Intel Core i5 / AMD Ryzen 5 (4+ Cores, 2.5 GHz+)\n"
        "• Memory: 8 GB RAM minimum (16 GB recommended for SB3 training)\n"
        "• Storage: 2 GB available SSD storage for virtual environments\n"
        "• Client Environment: Modern Chromium-based or Firefox browser"
    )
    for p in tf_tc.paragraphs:
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    add_notes(s9,
        "On slide 9, we review our quality attributes and engineering specifications. "
        "A standout engineering feature is NFR-03: our persistence repository implements the Strategy Pattern. "
        "If the Supabase connection drops, it automatically falls back to an in-memory session cache so the user "
        "experience is never interrupted. In terms of tech stack, we chose FastAPI because of its asynchronous ASGI "
        "performance, automatic OpenAPI Swagger generation, and robust Pydantic data validation. "
        "We also acknowledge a cloud reality: on Render free-tier, the server spins down when idle, resulting in a cold-start delay.\n\n"
        "Likely Viva Question: Why choose FastAPI over traditional Django or Flask?\n"
        "Suggested Answer: FastAPI provides native async support, lightning-fast execution via Starlette and Uvicorn, automatic "
        "request validation through Pydantic type hints, and self-documenting Swagger UI at /docs without third-party plugins."
    )

    # =========================================================================
    # SLIDE 10: SYSTEM ARCHITECTURE
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    apply_bg(s10)
    add_header(s10, "Multi-Tier System Architecture & Module Interconnects", "Architecture & Design", 10)

    # Tier 1: Client
    add_card(s10, Inches(0.8), Inches(1.4), Inches(3.6), Inches(5.3), "Client Presentation Tier (Vercel)", border_color=ACCENT_CYAN)
    tb_t1 = s10.shapes.add_textbox(Inches(0.95), Inches(1.85), Inches(3.3), Inches(4.7))
    t1 = tb_t1.text_frame
    t1.word_wrap = True
    t1.text = (
        "[React 18 + Vite SPA]\n\n"
        "• Dashboard Module:\n"
        "Real-time KPI metrics, active threats.\n\n"
        "• Topology Canvas:\n"
        "Interactive 9-node network visualizer.\n\n"
        "• Simulation Lab:\n"
        "Parameter controls (seed, honeypot, sensitivity).\n\n"
        "• Defense Comparison Lab:\n"
        "Dual-engine side-by-side run inspector.\n\n"
        "• RL Defense Lab:\n"
        "Gymnasium observation/action visualizer.\n\n"
        "• Event Timeline & Run History:\n"
        "Chronological audit logs."
    )
    for p in t1.paragraphs:
        p.font.size = Pt(9.5)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    # Tier 2: Backend API
    add_card(s10, Inches(4.8), Inches(1.4), Inches(3.7), Inches(5.3), "FastAPI Application Tier (Render)", border_color=ACCENT_GREEN)
    tb_t2 = s10.shapes.add_textbox(Inches(4.95), Inches(1.85), Inches(3.4), Inches(4.7))
    t2 = tb_t2.text_frame
    t2.word_wrap = True
    t2.text = (
        "[FastAPI RESTful Web Service]\n\n"
        "• API Router & Middleware:\n"
        "CORS handling, Pydantic request validation.\n\n"
        "• Core Simulation Engine:\n"
        "4-Phase deterministic PRNG kill-chain loop.\n\n"
        "• NetworkX Graph Manager:\n"
        "DiGraph node status & risk propagation.\n\n"
        "• Persistence Coordinator:\n"
        "Dual-mode Supabase/In-Memory repository.\n\n"
        "• Comparative Benchmark Service:\n"
        "Dual run orchestration & delta computation."
    )
    for p in t2.paragraphs:
        p.font.size = Pt(9.5)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    # Tier 3: Persistence & RL
    add_card(s10, Inches(8.8), Inches(1.4), Inches(3.733), Inches(5.3), "Data & RL Computation Tier", border_color=ACCENT_AMBER)
    tb_t3 = s10.shapes.add_textbox(Inches(8.95), Inches(1.85), Inches(3.4), Inches(4.7))
    t3 = tb_t3.text_frame
    t3.word_wrap = True
    t3.text = (
        "[Supabase PostgreSQL & RL Engine]\n\n"
        "• PostgreSQL Cloud Database:\n"
        "  - simulation_runs (UUID PK, JSONB metrics)\n"
        "  - network_nodes (Node states, coordinates)\n"
        "  - simulation_events (Agent, severity, actions)\n\n"
        "• Gymnasium Environment:\n"
        "  - CyberDefenseEnv (gym.Env)\n"
        "  - Box(11) State Vector | Discrete(6) Actions\n\n"
        "• Stable-Baselines3 Pipeline:\n"
        "  - PPO (Proximal Policy Optimization)\n"
        "  - Rule-Based & Random Baseline Agents\n"
        "  - Artifact: ppo_defense.zip"
    )
    for p in t3.paragraphs:
        p.font.size = Pt(9.5)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    add_notes(s10,
        "Slide 10 details our end-to-end 3-tier architecture. "
        "On the left is the client tier built with React and Vite, hosted on Vercel's global edge network. "
        "It communicates via asynchronous HTTPS REST calls with our FastAPI backend running on Render. "
        "The backend orchestrates the NetworkX graph engine and deterministic simulation loop. "
        "On the right, we have two distinct engines: the Supabase PostgreSQL database for permanent audit storage, "
        "and the Gymnasium / Stable-Baselines3 reinforcement learning pipeline. All data flows between tiers are "
        "strictly typed using Pydantic schemas, eliminating runtime type mismatches.\n\n"
        "Likely Viva Question: How do the frontend and backend communicate securely?\n"
        "Suggested Answer: Through CORS-restricted RESTful JSON endpoints. Sensitive database service keys exist only "
        "in Render backend environment variables; the frontend never touches database credentials."
    )

    # =========================================================================
    # SLIDE 11: DATA FLOW DIAGRAM AND APPLICATION WORKFLOW
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    apply_bg(s11)
    add_header(s11, "Data Flow Diagram (DFD Level-1) & Simulation Life Cycle", "Workflow & Execution", 11)

    steps = [
        ("Step 1: User Request", "User specifies parameters (Seed, Sensitivity, Honeypot toggle) on React UI and clicks 'Run Simulation'."),
        ("Step 2: API Ingestion & Validation", "HTTP POST /simulation/run dispatched. FastAPI validates payload using Pydantic SimulationRequest schema."),
        ("Step 3: Graph & PRNG Initialization", "SimulationEngine initializes Random(seed) and loads base 9-node NetworkX DiGraph topology."),
        ("Step 4: 4-Phase Kill-Chain Loop", "Engine traverses phases: Red Team attempts exploits; Blue Team applies detection & containment logic."),
        ("Step 5: Telemetry & Status Propagation", "Events recorded; node statuses update (Clean -> Suspicious -> Compromised -> Isolated)."),
        ("Step 6: Metric Aggregation & Persistence", "Engine calculates detection rate, containment rate, and duration; Supabase repository writes 3 tables."),
        ("Step 7: JSON Response & UI Render", "FastAPI returns SimulationResult; React updates dashboard, network graph badges, and event timeline.")
    ]

    for idx, (st, desc) in enumerate(steps):
        top_y = Inches(1.35 + idx * 0.77)
        c = add_card(s11, Inches(0.8), top_y, Inches(11.733), Inches(0.68), border_color=ACCENT_CYAN if idx in (0, 3, 5) else CARD_BORDER)
        tb_st = s11.shapes.add_textbox(Inches(1.0), top_y + Inches(0.08), Inches(11.333), Inches(0.55))
        tf_s = tb_st.text_frame
        tf_s.word_wrap = True
        p_st = tf_s.paragraphs[0]
        p_st.text = f"{st}: "
        p_st.font.size = Pt(11)
        p_st.font.bold = True
        p_st.font.color.rgb = ACCENT_CYAN
        p_st.font.name = "Segoe UI"
        run_desc = p_st.add_run()
        run_desc.text = desc
        run_desc.font.size = Pt(10)
        run_desc.font.bold = False
        run_desc.font.color.rgb = TEXT_WHITE

    add_notes(s11,
        "Slide 11 illustrates the end-to-end data flow when a user clicks 'Run Simulation'. "
        "The request starts in React, travels via HTTP POST to FastAPI, where Pydantic checks input validity. "
        "In Step 3, the engine seeds the PRNG and clones the NetworkX network model. "
        "Step 4 executes the four-phase kill chain where Red and Blue agents interact. "
        "In Step 6, metrics are computed and persisted across three relational tables in Supabase: simulation_runs, "
        "network_nodes, and simulation_events. Finally, in Step 7, the frontend receives the full JSON response "
        "and dynamically re-renders the topology nodes in real time.\n\n"
        "Likely Viva Question: What happens if a user runs a simulation with the exact same seed twice?\n"
        "Suggested Answer: Because our engine seeds Python's Random class directly with that integer, every single attack action, "
        "containment roll, timestamp offset, and final metric will be 100% bit-for-bit identical, demonstrating true scientific determinism."
    )

    # =========================================================================
    # SLIDE 12: NETWORK TOPOLOGY AND THREAT MODEL
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    apply_bg(s12)
    add_header(s12, "Enterprise Network Topology & Multi-Phase Threat Model", "Network & Threat Model", 12)

    # Top: 9 Assets Table
    top_headers = ["Asset ID", "Asset Label", "Node Type", "Risk Score", "Network Role & Security Purpose"]
    top_data = [
        ["firewall-1", "Perimeter Firewall", "Firewall", "0.10", "Network boundary ingress/egress filtering and external traffic control."],
        ["user-1", "Employee Workstation", "Endpoint", "0.30", "Initial attack vector target; susceptible to simulated phishing emails."],
        ["user-2", "Admin Workstation", "Endpoint", "0.40", "Privileged endpoint with administrative access to enterprise servers."],
        ["identity-1", "Identity Server", "Server", "0.50", "Active Directory / SSO server; target of credential-harvesting exploits."],
        ["app-1", "Application Server", "Server", "0.40", "Internal business application hosting customer data processing logic."],
        ["fileserver-1", "File Server", "Server", "0.35", "Shared enterprise network repository; target for lateral file enumeration."],
        ["db-1", "Database Server", "Database", "0.60", "Crown Jewel relational database holding confidential corporate records."],
        ["siem-1", "SIEM Monitor", "Monitoring", "0.10", "Centralized security telemetry collection; monitors all server interactions."],
        ["honeypot-1", "Decoy Server", "Honeypot", "0.00", "Deceptive decoy asset; any access immediately flags attacker position."]
    ]
    col_wtop = [Inches(1.4), Inches(2.2), Inches(1.3), Inches(1.1), Inches(5.733)]
    add_table(s12, Inches(0.8), Inches(1.35), Inches(11.733), Inches(3.6), 10, 5, col_wtop, top_headers, top_data)

    # Bottom: 4 Threat Phases Cards
    phases = [
        ("Phase 1: Initial Access", "Phishing campaign delivered to user-1; credential theft attempted on identity-1."),
        ("Phase 2: Lateral Movement", "Pivoting from compromised endpoint to app-1; privilege escalation attempted."),
        ("Phase 3: Target Acquisition", "Schema reconnaissance on db-1; attacker probes decoy server (honeypot-1)."),
        ("Phase 4: Data Exfiltration", "Bulk exfiltration attempt from db-1; persistence backdoor attempted on fileserver-1.")
    ]
    for idx, (p_title, p_desc) in enumerate(phases):
        left_x = Inches(0.8 + idx * 2.98)
        c = add_card(s12, left_x, Inches(5.15), Inches(2.85), Inches(1.7), p_title, border_color=ACCENT_RED if idx == 3 else CARD_BORDER)
        tb_p = s12.shapes.add_textbox(left_x + Inches(0.12), Inches(5.55), Inches(2.6), Inches(1.2))
        tf_p = tb_p.text_frame
        tf_p.word_wrap = True
        tf_p.text = p_desc
        for p in tf_p.paragraphs:
            p.font.size = Pt(9.5)
            p.font.color.rgb = TEXT_WHITE
            p.font.name = "Segoe UI"

    add_notes(s12,
        "Slide 12 breaks down our 9-asset network topology and 4-phase threat model. "
        "The table displays all 9 nodes defined in backend/engine/network.py, along with their risk scores. "
        "Notice that Database Server (db-1) has the highest risk score (0.60) because it holds critical corporate data. "
        "The Honeypot Decoy (honeypot-1) has a risk score of 0.00, meaning it has no legitimate business value: "
        "any interaction with it is 100% guaranteed to be malicious. Below, our 4 threat phases align with the standard "
        "MITRE ATT&CK cyber kill chain: Initial Access, Lateral Movement, Target Acquisition, and Exfiltration.\n\n"
        "Likely Viva Question: Why is the honeypot crucial to the Blue Team's defense?\n"
        "Suggested Answer: In enterprise security, detecting stealthy internal lateral movement is notoriously difficult. "
        "A honeypot acts as early-warning tripwire. Because legitimate users have no reason to access it, an alert on "
        "honeypot-1 carries zero false-alarm probability, immediately exposing the attacker's presence."
    )

    # =========================================================================
    # SLIDE 13: SIMULATION METHODOLOGY AND END-TO-END WORKFLOW
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    apply_bg(s13)
    add_header(s13, "Simulation Execution Methodology & Comparative Workflow", "Methodology", 13)

    # Left: Flowchart steps
    c_flow = add_card(s13, Inches(0.8), Inches(1.4), Inches(5.6), Inches(5.3), "Core Simulation Engine Flowchart")
    tb_fl = s13.shapes.add_textbox(Inches(0.95), Inches(1.85), Inches(5.3), Inches(4.7))
    tf_fl = tb_fl.text_frame
    tf_fl.word_wrap = True
    tf_fl.text = (
        "[START]\n"
        "  │  Load Simulation Parameters (seed, sensitivity, honeypot)\n"
        "  ▼\n"
        "[Initialize NetworkX DiGraph & Node Statuses: CLEAN]\n"
        "  │  Iterate Phase = 1 to 4\n"
        "  ▼\n"
        "[Red Team: Generate Phase Attack Vector]\n"
        "  │  Calculate effective probability = raw_prob * (1.0 - sensitivity * 0.6)\n"
        "  ▼\n"
        "[Attack Succeeds?]\n"
        "  ├── YES ──> Node Status -> COMPROMISED / HONEYPOT_HIT\n"
        "  └── NO  ──> Node Status -> SUSPICIOUS\n"
        "  ▼\n"
        "[Blue Team: Detection Evaluation]\n"
        "  ├── DETECTED ──> Deploy Defense; Node Status -> ISOLATED; Block Count++\n"
        "  └── MISSED   ──> Check False Alarm chance (8% on clean node)\n"
        "  ▼\n"
        "[Phase < 4 ?] ── YES ──> Advance Phase Loop\n"
        "  │ NO\n"
        "  ▼\n"
        "[Compute Metrics -> Persist Supabase -> Return JSON] ──> [END]"
    )
    for p in tf_fl.paragraphs:
        p.font.size = Pt(9.5)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Consolas"

    # Right: Controlled Comparison Lab Workflow
    c_comp = add_card(s13, Inches(6.8), Inches(1.4), Inches(5.733), Inches(5.3), "Controlled A/B Defense Comparison Lab")
    tb_cp = s13.shapes.add_textbox(Inches(6.95), Inches(1.85), Inches(5.4), Inches(4.7))
    tf_cp = tb_cp.text_frame
    tf_cp.word_wrap = True
    tf_cp.text = (
        "Side-by-Side Controlled Experiment Methodology:\n\n"
        "• Experimental Hypothesis:\n"
        "Hardened defensive posture (high sensitivity + active honeypot) yields superior threat containment and data protection compared to baseline posture under identical attack vectors.\n\n"
        "• Configuration A: Baseline Posture\n"
        "  - Detection Sensitivity: 40% (0.40)\n"
        "  - Honeypot Monitoring: DISABLED\n"
        "  - Aggressive Red Tactics: DISABLED\n"
        "  - Seed: 42 (Constant Controlled Seed)\n\n"
        "• Configuration B: Hardened Posture\n"
        "  - Detection Sensitivity: 85% (0.85)\n"
        "  - Honeypot Monitoring: ENABLED\n"
        "  - Aggressive Red Tactics: DISABLED\n"
        "  - Seed: 42 (Constant Controlled Seed)\n\n"
        "• Objective Metric Delta:\n"
        "The system executes both runs back-to-back with Seed 42, computing exact deltas (Δ Threats Detected, Δ Attacks Blocked, Δ Compromised Assets). This isolates defensive efficacy from attack variance."
    )
    for p in tf_cp.paragraphs:
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    add_notes(s13,
        "Slide 13 outlines our simulation methodology and A/B testing workflow. "
        "On the left, the flowchart demonstrates the exact logic executed in backend/engine/simulation.py. "
        "Notice the decision diamond for attack success: the probability of attack success is modified both by node risk "
        "and Blue Team sensitivity. If detected, Blue Team deploys defense and isolates the compromised node. "
        "On the right, we present the Defense Comparison Lab. By fixing the seed to 42 for both Configuration A (40% sensitivity, "
        "no honeypot) and Configuration B (85% sensitivity, honeypot enabled), we can scientifically measure the precise "
        "marginal benefit of enabling honeypots without introducing stochastic attack noise.\n\n"
        "Likely Viva Question: Why is fixing the seed to 42 necessary in the defense comparison lab?\n"
        "Suggested Answer: In scientific experimentation, you must only alter one independent variable at a time. "
        "If different seeds were used, Configuration B might face an entirely different attack path than Configuration A, "
        "making it impossible to determine whether superior containment was caused by the defense or a weaker attack."
    )

    # =========================================================================
    # SLIDE 14: REINFORCEMENT LEARNING FORMULATION
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    apply_bg(s14)
    add_header(s14, "Reinforcement Learning Formulation: Gymnasium Environment & PPO", "Reinforcement Learning", 14)

    # Left: Observation & Actions
    c_spaces = add_card(s14, Inches(0.8), Inches(1.4), Inches(5.6), Inches(5.3), "MDP Spaces: Observation & Action")
    tb_sp = s14.shapes.add_textbox(Inches(0.95), Inches(1.85), Inches(5.3), Inches(4.7))
    tf_sp = tb_sp.text_frame
    tf_sp.word_wrap = True
    tf_sp.text = (
        "Observation Space: Box(11,) in [0.0, 1.0]\n"
        "• Indices 0–8 (Asset Security States):\n"
        "  - 0.00: Clean (Nominal operational state)\n"
        "  - 0.25: Suspicious (Unconfirmed alert/probe)\n"
        "  - 0.50: Compromised (Active adversary access)\n"
        "  - 0.75: Isolated (Quarantined by Blue Team)\n"
        "  - 1.00: Honeypot Tripped (Decoy accessed)\n"
        "• Index 9: Honeypot Tripped Flag (0.0 or 1.0)\n"
        "• Index 10: Normalized Attack Phase (0.25, 0.50, 0.75, 1.00)\n\n"
        "Action Space: Discrete(6)\n"
        "• Action 0: PASSIVE_MONITOR (Observe telemetry; zero intervention)\n"
        "• Action 1: ISOLATE_WORKSTATION (Quarantine user-1 endpoint)\n"
        "• Action 2: FREEZE_IDENTITY_SESSION (Lock identity-1 tokens)\n"
        "• Action 3: ISOLATE_APP_SERVER (Quarantine app-1 server)\n"
        "• Action 4: LOCKDOWN_DATABASE (Restrict db-1 inbound connections)\n"
        "• Action 5: BLOCK_PERIMETER_FIREWALL (Apply perimeter block)"
    )
    for p in tf_sp.paragraphs:
        p.font.size = Pt(9.5)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    # Right: Reward Function & PPO
    c_rew = add_card(s14, Inches(6.8), Inches(1.4), Inches(5.733), Inches(5.3), "Reward Function & PPO Optimization")
    tb_rw = s14.shapes.add_textbox(Inches(6.95), Inches(1.85), Inches(5.4), Inches(4.7))
    tf_rw = tb_rw.text_frame
    tf_rw.word_wrap = True
    tf_rw.text = (
        "Mathematical Reward Function R(s, a):\n"
        "• +8.0 : Successful Asset Containment (quarantining compromised node)\n"
        "• +5.0 : Honeypot Alert (adversary engaged decoy)\n"
        "• -2.0 : False Positive Penalty (isolating clean production asset)\n"
        "• -10.0: Critical Breach Penalty (uncontained database compromise)\n"
        "• -0.2 : Per-Step Latency Cost (incentivizes swift containment)\n"
        "• +15.0: Mission Success Bonus (data fully protected at episode end)\n"
        "• -15.0: Mission Failure Penalty (data exfiltration succeeded)\n\n"
        "Proximal Policy Optimization (PPO) Framework:\n"
        "• Clipped Surrogate Objective Function:\n"
        "  L_CLIP(θ) = E [ min( r_t(θ) A_t,  clip(r_t(θ), 1-ε, 1+ε) A_t ) ]\n"
        "• Policy Network: MlpPolicy (Multi-Layer Perceptron)\n"
        "• Hyperparameters: lr=0.001, n_steps=64, batch_size=32, γ=0.95\n"
        "• Current Status: Untrained Baseline exposed in UI."
    )
    for p in tf_rw.paragraphs:
        p.font.size = Pt(9.5)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    add_notes(s14,
        "Slide 14 is our theoretical reinforcement learning core. "
        "We model cyber defense as an MDP with an 11-dimensional observation vector and 6 discrete actions. "
        "Notice the reward function: it carefully balances security with business continuity. Quarantining a compromised "
        "server awards +8.0, but isolating a clean server deducts -2.0 for business disruption. If the database is breached, "
        "the agent incurs a heavy -10.0 penalty. We selected PPO (Proximal Policy Optimization) because its clipped surrogate "
        "objective prevents policy updates from taking destructively large steps. We clearly note that while the environment "
        "and training harness in backend/rl/env.py are fully built, the deployed interface currently displays the Untrained Baseline.\n\n"
        "Likely Viva Question: Why is PPO preferred over standard Q-learning or DQN for this environment?\n"
        "Suggested Answer: PPO is an on-policy Actor-Critic method with clipped probability ratios. Q-learning can destabilize "
        "in defensive cyber scenarios due to severe overestimation bias of large negative breach penalties, whereas PPO provides "
        "smooth, monotonic policy improvement."
    )

    # =========================================================================
    # SLIDE 15: DATABASE DESIGN AND DATA MODEL
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    apply_bg(s15)
    add_header(s15, "Relational Database Design & Supabase PostgreSQL Schema", "Database Architecture", 15)

    db_headers = ["Table Name", "Column Name", "Data Type", "Constraints / Keys", "Functional Storage Purpose"]
    db_data = [
        ["simulation_runs", "id", "UUID", "PRIMARY KEY", "Unique simulation execution identifier."],
        ["simulation_runs", "status", "TEXT", "NOT NULL, DEFAULT 'completed'", "Execution status ('completed', 'failed', 'in_progress')."],
        ["simulation_runs", "started_at / completed_at", "TIMESTAMPTZ", "NOT NULL / NULLABLE", "ISO 8601 audit timestamps for runtime tracking."],
        ["simulation_runs", "metrics", "JSONB", "NOT NULL, DEFAULT '{}'::jsonb", "Structured JSONB containing detection_rate, blocked, etc."],
        ["network_nodes", "id", "BIGSERIAL", "PRIMARY KEY", "Internal auto-increment node record identifier."],
        ["network_nodes", "simulation_run_id", "UUID", "FOREIGN KEY -> simulation_runs(id)", "Cascade-delete reference linking node states to run."],
        ["network_nodes", "node_key / label", "TEXT", "NOT NULL", "Fictional asset ID (e.g. 'db-1') and human-readable label."],
        ["network_nodes", "metadata", "JSONB", "NOT NULL, DEFAULT '{}'::jsonb", "Node state, risk_score, description, and (x, y) coordinates."],
        ["simulation_events", "id", "BIGSERIAL", "PRIMARY KEY", "Internal chronological security event identifier."],
        ["simulation_events", "simulation_run_id", "UUID", "FOREIGN KEY -> simulation_runs(id)", "Links event sequence to specific simulation run."],
        ["simulation_events", "occurred_at / agent", "TIMESTAMPTZ / TEXT", "NOT NULL", "Virtual timestamp and acting agent ('red' or 'blue')."],
        ["simulation_events", "severity / action", "TEXT / TEXT", "NOT NULL", "Severity ('low', 'medium', 'high', 'critical') and action type."],
        ["simulation_events", "details", "JSONB", "NOT NULL, DEFAULT '{}'::jsonb", "Action success status, attack phase, and event UUID."]
    ]
    col_wdb = [Inches(1.8), Inches(2.2), Inches(1.8), Inches(2.8), Inches(3.133)]
    add_table(s15, Inches(0.8), Inches(1.4), Inches(11.733), Inches(5.3), 14, 5, col_wdb, db_headers, db_data)

    add_notes(s15,
        "Slide 15 presents our actual verified database schema from supabase/migrations/20261027000000_initial_schema.sql. "
        "The schema utilizes three relational tables: simulation_runs, network_nodes, and simulation_events. "
        "Notice the rigorous use of PostgreSQL features: primary keys, foreign key constraints with ON DELETE CASCADE, "
        "and B-Tree indexes on started_at and run_id for fast analytics querying. We also utilize JSONB columns for flexible, "
        "semi-structured storage of simulation metrics and node metadata without requiring schema migrations whenever new "
        "telemetry parameters are added. Row Level Security (RLS) is enabled across all three tables.\n\n"
        "Likely Viva Question: Why use JSONB for metrics instead of traditional relational columns?\n"
        "Suggested Answer: JSONB provides binary JSON indexing in PostgreSQL, allowing fast querying while providing schema "
        "flexibility to store evolving multi-agent telemetry metrics (e.g. new attack vectors or RL rewards) without altering "
        "table structures."
    )

    # =========================================================================
    # SLIDE 16: IMPLEMENTATION DETAILS AND CODE SNIPPETS
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    apply_bg(s16)
    add_header(s16, "Verified Codebase Implementation & Core Snippets", "Implementation", 16)

    # Snippet 1: Simulation Engine Run
    c_sn1 = add_card(s16, Inches(0.8), Inches(1.4), Inches(5.6), Inches(5.3), "Snippet A: Simulation Execution (engine/simulation.py)", bg_color=CODE_BG)
    tb_sn1 = s16.shapes.add_textbox(Inches(0.95), Inches(1.85), Inches(5.3), Inches(4.7))
    tf1 = tb_sn1.text_frame
    tf1.word_wrap = True
    tf1.text = (
        "class SimulationEngine:\n"
        "    def run(self, req: SimulationRequest) -> SimulationResult:\n"
        "        resolved_seed = req.seed if req.seed is not None \\\n"
        "                        else _stdlib_random.randint(0, 2**31 - 1)\n"
        "        rng = Random(resolved_seed)\n"
        "        config = _make_config(req, resolved_seed)\n"
        "        ...\n"
        "        # Detection sensitivity reduces attack success\n"
        "        effective_prob = raw_prob * (1.0 - config.detection_sensitivity * 0.6)\n"
        "        attack_succeeded = rng.random() < effective_prob\n"
        "        ...\n"
        "        detected = (config.honeypot_enabled and is_honeypot) or \\\n"
        "                   (rng.random() < config.detection_sensitivity)\n"
        "        if detected:\n"
        "            red_phase_node_detected.add((phase, atk_node))\n"
        "            # Containment updates node to ISOLATED\n"
        "            if contain_success:\n"
        "                node_status[atk_node] = NodeStatus.ISOLATED\n\n"
        "Technical Annotation:\n"
        "• Pure deterministic PRNG ensures 100% reproducible execution.\n"
        "• Sensitivity directly regulates attack success and detection."
    )
    for p in tf1.paragraphs:
        p.font.size = Pt(8.5)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Consolas"

    # Snippet 2: Gymnasium Observation Vector
    c_sn2 = add_card(s16, Inches(6.8), Inches(1.4), Inches(5.733), Inches(5.3), "Snippet B: Gymnasium Env & State Vector (rl/env.py)", bg_color=CODE_BG)
    tb_sn2 = s16.shapes.add_textbox(Inches(6.95), Inches(1.85), Inches(5.4), Inches(4.7))
    tf2 = tb_sn2.text_frame
    tf2.word_wrap = True
    tf2.text = (
        "class CyberDefenseEnv(gym.Env):\n"
        "    def __init__(self, seed=None, honeypot_enabled=True, ...):\n"
        "        # 11-dimensional observation vector\n"
        "        self.observation_space = spaces.Box(\n"
        "            low=0.0, high=1.0, shape=(11,), dtype=np.float32\n"
        "        )\n"
        "        # 6 discrete Blue Team actions\n"
        "        self.action_space = spaces.Discrete(6)\n\n"
        "    def _get_obs(self) -> np.ndarray:\n"
        "        obs = np.zeros(11, dtype=np.float32)\n"
        "        # Node states 0..8 (clean: 0.0, suspicious: 0.25, ...)\n"
        "        for i, node in enumerate(NODE_LIST):\n"
        "            st = self.node_states.get(node, 'clean')\n"
        "            obs[i] = STATE_ENCODING.get(st, 0.0)\n"
        "        # Index 9: Honeypot tripped flag (0.0 or 1.0)\n"
        "        obs[9] = 1.0 if self.honeypot_tripped else 0.0\n"
        "        # Index 10: Normalized attack phase (0.25 to 1.0)\n"
        "        obs[10] = float(self.current_phase) / 4.0\n"
        "        return obs\n\n"
        "Technical Annotation:\n"
        "• State array strictly normalized in [0.0, 1.0] for neural stability."
    )
    for p in tf2.paragraphs:
        p.font.size = Pt(8.5)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Consolas"

    add_notes(s16,
        "Slide 16 displays two real, verified snippets straight from our GitHub repository. "
        "Snippet A from backend/engine/simulation.py shows our deterministic PRNG seeding and the mathematical formula "
        "governing attack success. Notice how detection sensitivity reduces the effective probability of an attack succeeding. "
        "If a honeypot is enabled and hit, detection is guaranteed. "
        "Snippet B from backend/rl/env.py shows the Gymnasium CyberDefenseEnv implementation. Notice how the 11-dimensional "
        "observation vector is assembled: indices 0 to 8 encode normalized asset states, index 9 is the honeypot flag, "
        "and index 10 represents the normalized attack phase. All inputs are bounded between 0.0 and 1.0, which is critical "
        "for neural network gradient stability in PPO.\n\n"
        "Likely Viva Question: Why do you normalize the state vector values between 0.0 and 1.0?\n"
        "Suggested Answer: Neural network optimizers like Adam use gradient descent. Unbounded inputs lead to exploding gradients "
        "and slow convergence; normalizing state features between 0.0 and 1.0 ensures well-conditioned gradient updates."
    )

    # =========================================================================
    # SLIDE 17: EVALUATION RESULTS AND DASHBOARD
    # =========================================================================
    s17 = prs.slides.add_slide(blank_layout)
    apply_bg(s17)
    add_header(s17, "Simulation Evaluation Metrics & Baseline Benchmarking", "Evaluation & Results", 17)

    # Top: Dashboard Snapshot Metrics
    add_card(s17, Inches(0.8), Inches(1.4), Inches(11.733), Inches(1.8), "Simulated Audit Dashboard Observation (11 Persisted Runs)")
    tb_aud = s17.shapes.add_textbox(Inches(0.95), Inches(1.75), Inches(11.433), Inches(1.35))
    tf_a = tb_aud.text_frame
    tf_a.word_wrap = True
    tf_a.text = (
        "• Total Persisted Audit Runs: 11 completed simulation cycles in Supabase.\n"
        "• Mean Detection Rate: 84.4% (76 of 90 total simulated Red Team attack vectors detected).\n"
        "• Successful Threat Containment Rate: 74.4% (67 mitigated or blocked attack actions).\n"
        "• Recorded False-Positive Rate: 0.0 per run (zero false alarms recorded under high-sensitivity threshold).\n"
        "• Total Compromised Assets: 15 distinct node compromises across all runs (Average: 1.36 compromised nodes per run).\n"
        "• Note on Data Status: These figures reflect simulated telemetry observations from seed runs, not real-world penetration test data."
    )
    for p in tf_a.paragraphs:
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    # Bottom: RL Baseline Comparison Table
    add_card(s17, Inches(0.8), Inches(3.35), Inches(11.733), Inches(3.4), "RL Defense Lab: Baseline Comparative Evaluation (25 Seeded Episodes)")
    
    rl_headers = ["Evaluated Agent Policy", "Mean Cumulative Reward", "Reward Std Dev (±)", "Data Protection Rate", "Avg Attacks Blocked", "Avg False Isolations", "Evaluation Status"]
    rl_data = [
        ["Rule-Based Defender (Heuristic)", "29.12", "±4.43", "100.0%", "1.64", "0.60", "Completed Baseline"],
        ["Random Baseline Agent", "5.20", "±21.45", "52.0%", "1.28", "1.52", "Completed Baseline"],
        ["Trained PPO Defender Agent", "—", "—", "—", "—", "—", "UNTRAINED (Awaiting Convergence)"]
    ]
    col_wrl = [Inches(2.5), Inches(1.6), Inches(1.5), Inches(1.6), Inches(1.5), Inches(1.5), Inches(1.533)]
    add_table(s17, Inches(0.95), Inches(3.8), Inches(11.433), Inches(1.6), 4, 7, col_wrl, rl_headers, rl_data)

    tb_disc = s17.shapes.add_textbox(Inches(0.95), Inches(5.6), Inches(11.433), Inches(1.0))
    tf_d = tb_disc.text_frame
    tf_d.word_wrap = True
    tf_d.text = (
        "Empirical Insights & Scientific Discussion:\n"
        "• Rule-Based Defender achieves a high mean reward (29.12) and 100% data protection by locking down the database whenever Phase >= 3.\n"
        "• Random Baseline exhibits high reward variance (±21.45) and frequently isolates clean nodes (1.52 false isolations), illustrating why unguided action selection fails.\n"
        "• PPO Agent row is transparently left blank: we do not fabricate trained weights. Training is planned for Phase-3 final evaluation."
    )
    for p in tf_d.paragraphs:
        p.font.size = Pt(9.5)
        p.font.color.rgb = TEXT_MUTED
        p.font.name = "Segoe UI"

    add_notes(s17,
        "Slide 17 covers our evaluation findings. The top card outlines 11 persisted runs from our Supabase audit table, "
        "demonstrating an 84.4% detection rate and an average of 1.36 compromised assets per run. "
        "The bottom table presents the empirical baseline benchmark executed across 25 seeded episodes using our evaluation module. "
        "The Rule-Based Defender achieved a strong mean reward of 29.12 and 100% data protection because its heuristic locks down "
        "the database whenever Phase >= 3. In contrast, the Random Baseline has huge variance (±21.45) and a 52% failure rate. "
        "Most importantly, in full academic honesty, the Trained PPO Defender row is marked as UNTRAINED. We do not claim completed "
        "training results until we perform extensive hyperparameter sweeps in Phase-3.\n\n"
        "Likely Viva Question: Why did the Random baseline score 5.2 while Rule-Based scored 29.12?\n"
        "Suggested Answer: The Random baseline selects actions uniformly at random, frequently isolating clean servers (incurring -2.0 "
        "penalties) and failing to isolate the database during Phase 4, resulting in repeated -10.0 and -15.0 breach penalties."
    )

    # =========================================================================
    # SLIDE 18: PROJECT EXECUTION PLAN AND TIMELINE
    # =========================================================================
    s18 = prs.slides.add_slide(blank_layout)
    apply_bg(s18)
    add_header(s18, "Project Execution Timeline, Milestones & Phase Progress", "Project Management", 18)

    time_headers = ["Project Phase & Milestone", "Major Deliverables & Engineering Tasks", "Planned Window", "Target Deliverable", "Phase Status"]
    time_data = [
        ["Phase 1: Literature & Design", "Problem formulation, survey of DRL cyber literature, architecture blueprint.", "Month 1–2", "System Requirement Spec (SRS)", "COMPLETED"],
        ["Phase 2: Network & Engine", "NetworkX 9-node graph, 4-phase PRNG simulation engine, parameter tuning.", "Month 3–4", "Core Simulation Engine", "COMPLETED"],
        ["Phase 2: Full-Stack Integration", "FastAPI endpoints, React UI, Vercel/Render deployment, Supabase schema.", "Month 5–6", "Deployed Web Platform", "COMPLETED"],
        ["Phase 2: RL Env Foundation", "Gymnasium CyberDefenseEnv, Box(11) space, baseline evaluation scripts.", "Month 7 (Current)", "Gym Environment & Baseline", "COMPLETED (Phase-2)"],
        ["Phase 3: PPO Policy Training", "Multi-seed PPO training over 100k timesteps, reward convergence tuning.", "Month 8–9", "Trained PPO Model Artifact", "PLANNED (Phase-3)"],
        ["Phase 3: Comparative Evaluation", "Statistical benchmarking of PPO vs. Heuristics over 1000 randomized seeds.", "Month 9–10", "Final Empirical Evaluation", "PLANNED (Phase-3)"],
        ["Phase 3: Final Documentation", "Comprehensive thesis, viva preparation, open-source documentation release.", "Month 10–11", "Final Dissertation & Viva", "PLANNED (Phase-3)"]
    ]
    col_wt = [Inches(2.2), Inches(3.8), Inches(1.6), Inches(2.3), Inches(1.833)]
    add_table(s18, Inches(0.8), Inches(1.4), Inches(11.733), Inches(5.3), 8, 5, col_wt, time_headers, time_data)

    add_notes(s18,
        "Slide 18 details our engineering execution timeline across Phase-1, Phase-2, and the upcoming Phase-3. "
        "For this Phase-2 evaluation, all milestones from Phase 1 through Phase 2 are 100% completed: "
        "the architecture design, deterministic NetworkX engine, React frontend, FastAPI backend, Supabase persistence, "
        "and Gymnasium environment foundation. For Phase-3, our primary focus is the deep reinforcement learning convergence: "
        "training the PPO neural policy over 100,000 timesteps and conducting statistical evaluation across 1,000 seeds.\n\n"
        "Likely Viva Question: What are the immediate next steps before the final Phase-3 viva?\n"
        "Suggested Answer: The immediate next steps are running long-horizon PPO training on GPU/multi-core compute, tuning policy "
        "hyperparameters (learning rate, entropy coefficient), and generating statistical boxplots comparing PPO against rule-based defenses."
    )

    # =========================================================================
    # SLIDE 19: CONCLUSION, LIMITATIONS AND FUTURE SCOPE
    # =========================================================================
    s19 = prs.slides.add_slide(blank_layout)
    apply_bg(s19)
    add_header(s19, "Project Conclusion, Identified Limitations & Future Scope", "Conclusion & Roadmap", 19)

    # 3 Cards
    c_con = add_card(s19, Inches(0.8), Inches(1.4), Inches(3.6), Inches(4.3), "1. Phase-2 Achievements")
    tb_c = s19.shapes.add_textbox(Inches(0.95), Inches(1.85), Inches(3.3), Inches(3.7))
    tf_c = tb_c.text_frame
    tf_c.word_wrap = True
    tf_c.text = (
        "• Deployed Sandbox Platform:\n"
        "Successfully engineered a multi-tier cyber defense sandbox deployed on Vercel, Render, and Supabase.\n\n"
        "• Deterministic Reproducibility:\n"
        "Implemented seed-controlled simulation engine ensuring bit-for-bit event reproducibility.\n\n"
        "• A/B Defense Comparison Lab:\n"
        "Enabled controlled side-by-side benchmarking of security postures (Baseline vs. Hardened).\n\n"
        "• Formal Gymnasium RL Module:\n"
        "Constructed Box(11) / Discrete(6) CyberDefenseEnv with verified baseline evaluation."
    )
    for p in tf_c.paragraphs:
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    c_lim = add_card(s19, Inches(4.8), Inches(1.4), Inches(3.6), Inches(4.3), "2. Technical Limitations")
    tb_l = s19.shapes.add_textbox(Inches(4.95), Inches(1.85), Inches(3.3), Inches(3.7))
    tf_l = tb_l.text_frame
    tf_l.word_wrap = True
    tf_l.text = (
        "• Abstract Simulation Boundary:\n"
        "NetworkX graph models high-level state transitions; does not inspect physical TCP/IP packets.\n\n"
        "• Static Red Team Playbook:\n"
        "Attacker follows a parameterized stochastic kill chain rather than an adaptive adversarial RL agent.\n\n"
        "• Untrained PPO Policy:\n"
        "Trained neural weights are not yet converged; baseline comparisons currently use heuristic rules.\n\n"
        "• Scope Boundary:\n"
        "Designed for education and experimentation, not real enterprise deployment."
    )
    for p in tf_l.paragraphs:
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    c_fut = add_card(s19, Inches(8.8), Inches(1.4), Inches(3.7), Inches(4.3), "3. Future Scope (Phase-3)")
    tb_f = s19.shapes.add_textbox(Inches(8.95), Inches(1.85), Inches(3.4), Inches(3.7))
    tf_f = tb_f.text_frame
    tf_f.word_wrap = True
    tf_f.text = (
        "• Converged PPO Training:\n"
        "Train policy over 100,000+ timesteps and benchmark against heuristic baseline.\n\n"
        "• Multi-Agent Adversarial Co-Training:\n"
        "Implement Minimax / Self-Play MARL where Red and Blue agents train simultaneously.\n\n"
        "• LLM Explainability Assistant:\n"
        "Integrate LLM API to generate natural language explanations of containment actions for SOC analysts.\n\n"
        "• Dynamic Topology Expansion:\n"
        "Allow users to create custom subnets and add cloud infrastructure nodes dynamically."
    )
    for p in tf_f.paragraphs:
        p.font.size = Pt(10)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    # Bottom concluding banner
    add_card(s19, Inches(0.8), Inches(5.9), Inches(11.733), Inches(0.95), border_color=ACCENT_CYAN, bg_color=CARD_BG)
    tb_con_b = s19.shapes.add_textbox(Inches(1.0), Inches(5.95), Inches(11.333), Inches(0.85))
    tf_cb = tb_con_b.text_frame
    tf_cb.word_wrap = True
    tf_cb.text = "Concluding Vision: “ShadowAgent aims to make cybersecurity defense experimentation more visual, reproducible, and accessible for academic research and student learning.”"
    for p in tf_cb.paragraphs:
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.italic = True
        p.font.color.rgb = ACCENT_CYAN
        p.font.name = "Segoe UI"
        p.alignment = PP_ALIGN.CENTER

    add_notes(s19,
        "In our conclusion on Slide 19, we summarize our accomplishments and acknowledge current boundaries. "
        "ShadowAgent successfully solves the reproducibility challenge in cyber defense experimentation through "
        "deterministic PRNG seeding, graph modeling, and cloud persistence. We openly discuss our four limitations: "
        "it is an abstract simulation, the Red Team is parameterized rather than adaptive RL, and the PPO agent is awaiting "
        "final Phase-3 training. In our future scope, we plan to train the PPO model, introduce self-play multi-agent RL, "
        "and explore an LLM-powered incident explanation generator for SOC analysts. We conclude with our project vision: "
        "making cybersecurity experimentation visual, reproducible, and accessible.\n\n"
        "Likely Viva Question: How would an LLM be used in this project in the future?\n"
        "Suggested Answer: While RL decides WHICH defensive action to take, an LLM could convert raw telemetry logs and "
        "isolated node events into human-readable incident response summaries and executive forensic reports for SOC managers."
    )

    # =========================================================================
    # SLIDE 20: REFERENCES
    # =========================================================================
    s20 = prs.slides.add_slide(blank_layout)
    apply_bg(s20)
    add_header(s20, "Academic Research Publications & Technical References", "Bibliography", 20)

    # Two columns for 16 references
    c_r1 = add_card(s20, Inches(0.8), Inches(1.4), Inches(5.6), Inches(5.3), "Academic Peer-Reviewed Publications")
    tb_r1 = s20.shapes.add_textbox(Inches(0.95), Inches(1.85), Inches(5.3), Inches(4.7))
    tf_r1 = tb_r1.text_frame
    tf_r1.word_wrap = True
    tf_r1.text = (
        "[1] T. T. Nguyen and V. J. Reddi, “Deep Reinforcement Learning for Cyber Security: Advances, Challenges, and Open Problems,” IEEE TNNLS, 2023.\n\n"
        "[2] L. Yang et al., “A Survey for Deep Reinforcement Learning Based Network Intrusion Detection,” arXiv:2410.07612, 2024.\n\n"
        "[3] M. A. Tareq et al., “Deep Reinforcement Learning Approach for Cyberattack Detection,” Int. J. Online Biomed. Eng. (iJOE), 2024.\n\n"
        "[4] N. Palmer et al., “Deep Reinforcement Learning for Autonomous Cyber Defence: A Survey,” arXiv:2310.07745, 2023.\n\n"
        "[5] M. Jaber, “Transforming Cybersecurity Dynamics: Enhanced Self-Play Reinforcement Learning in IDPS,” IEEE SysCon, 2024.\n\n"
        "[6] S. Purves et al., “Causally Aware Reinforcement Learning Agents for Autonomous Cyber Defence,” Knowledge-Based Systems, 2024.\n\n"
        "[7] V. Chavali et al., “Off-Policy Actor-Critic Deep RL for Alert Prioritization in IDS,” Computers & Security, 2024.\n\n"
        "[8] M. Merzouk et al., “Adversarial Robustness of DRL-Based Intrusion Detection,” Int. J. Inf. Sec., 2024."
    )
    for p in tf_r1.paragraphs:
        p.font.size = Pt(8.5)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    c_r2 = add_card(s20, Inches(6.8), Inches(1.4), Inches(5.733), Inches(5.3), "Simulation Platforms & Technical Standards")
    tb_r2 = s20.shapes.add_textbox(Inches(6.95), Inches(1.85), Inches(5.4), Inches(4.7))
    tf_r2 = tb_r2.text_frame
    tf_r2.word_wrap = True
    tf_r2.text = (
        "[9] M. Standen et al., “CybORG: A Gym for the Development of Autonomous Cyber Agents,” arXiv:2108.09118, 2021.\n\n"
        "[10] Z. Ren et al., “ID-RDRL: A Deep RL-Based Feature Selection Intrusion Detection Model,” Scientific Reports, vol. 12, 2022.\n\n"
        "[11] “Dynamic Cyberattack Simulation: Integrating DRL with MITRE ATT&CK Framework,” MDPI Electronics, vol. 13, 2024.\n\n"
        "[12] J. Ren et al., “ARCS: Adaptive RL Framework for Automated Cybersecurity Incident Response,” MDPI Applied Sciences, vol. 15, 2025.\n\n"
        "[13] “Multi-Agent Reinforcement Learning for Cybersecurity: Classification and Survey,” Intelligent Systems with Applications, 2025.\n\n"
        "[14] J. Schulman et al., “Proximal Policy Optimization Algorithms,” arXiv:1707.06347, 2017.\n\n"
        "[15] Farama Foundation, “Gymnasium: A Standard Interface for Reinforcement Learning,” github.com/Farama-Foundation/Gymnasium.\n\n"
        "[16] A. Raffin et al., “Stable-Baselines3: Reliable Reinforcement Learning Implementations,” JMLR, 2021."
    )
    for p in tf_r2.paragraphs:
        p.font.size = Pt(8.5)
        p.font.color.rgb = TEXT_WHITE
        p.font.name = "Segoe UI"

    add_notes(s20,
        "Slide 20 provides our academic bibliography and technical references. "
        "The left column contains peer-reviewed research papers from IEEE TNNLS, Elsevier Knowledge-Based Systems, "
        "and Computers & Security covering DRL for cyber defense and causal incident response. "
        "The right column cites foundational simulation frameworks (CybORG, ARCS), the original PPO algorithmic paper "
        "by Schulman et al. (2017), Farama Foundation Gymnasium documentation, and Stable-Baselines3. "
        "All references conform to IEEE standard citation formatting.\n\n"
        "Concluding Viva Remark: Thank you respected examiners and faculty for your time and guidance. "
        "I am now open to your questions and eager to demonstrate the live deployed application."
    )

    # Save presentation
    output_path = "ShadowAgent_Phase2_Evaluation.pptx"
    prs.save(output_path)
    print(f"[SUCCESS] Complete 20-slide presentation generated successfully at: {output_path}")

if __name__ == "__main__":
    create_complete_presentation()
