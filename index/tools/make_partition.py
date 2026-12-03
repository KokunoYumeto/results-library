"""Write PARTITION.tsv: the slices of the research runs (field_experts/INTAKE_LEDGER.tsv, kind research) for the
results index, with their owner and state. Main 329fb1e6 (Claude Opus 5.5 at effort max), 25 Nov 2026."""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SL = [
    ("S00a", "papers", "T1 (and OpenAI's Singer manuscript)", "main", "merged 25 Nov"),
    ("S00b", "sweep 3", "MOONSHINE_AFTER_ALPOGE", "main", "merged 25 Nov"),
    ("S01", "sweep 3: RH cluster 1", "ALP_CONNES ALP_MACHINE ALPOGE_BRIDGES ALPOGE_GCT AN_GRH CX_GRH", "", "open"),
    ("S02", "sweep 3: RH cluster 2", "GRH_ALGORITHMS GRH_ALGORITHMS_FINISH GRH_NIGHT HECKE_DIV MAS_ARTIN KTOWER", "", "open"),
    ("S03", "sweep 3: RH cluster 3", "BEYOND_DIRICHLET CONNES_AFTER_RH NIGHT_AFTER_ALPOGE DEG_L DP_MULT BR_PENCIL", "main", "in progress"),
    ("S04", "sweep 3: zeta and theta", "ZETA_HEAT ZETA_NEXT ZETA_TWO THETA3 TRACE_DET SIGN_NEXT", "", "open"),
    ("S05", "sweep 3: Hodge", "HODGE_BOUNDED_CYCLES HODGE_DIVISION HODGE_EFFECTIVE HODGE_FINISH HODGE_SIGN", "", "open"),
    ("S06", "sweep 3: GCT", "GCT_GINEQ GCT_KRON GCT_NSRH GCT_OBS GCT_PLETH GCT_POS CUE_GCT", "", "open"),
    ("S07", "sweep 3: complexity and counting", "C44_POS ARCH_ALG NEG_NIGHT VPVNP_HINGE VPVNP_WIRE_GEOMETRY "
     "THETA_CIRCUIT_SIZE FLEET_HARD_LINKS COUNTING_VARIETIES", "", "open"),
    ("S08", "sweep 3: Grothendieck's questions, Polish runs", "POLISH_ALGEBRAIC_GEOMETRY POLISH_CRISTAUX "
     "POLISH_TOPOLOGY_PERIODS IHARA_AFTER_STEP17 NIGHT_GROTHENDIECK_QUESTIONS JAC1964", "", "open"),
    ("S09", "sweep 3: archive lines", "K17 DELTA23 FERMAT_SECTIONS FINMON_CP2 GT_AFTER_H17 GHOSTS SPLIT_ZERO_AFTER_FGJM "
     "EGA_ES_FINISH", "", "open"),
    ("S10", "sweep 3: RESEARCH_SA 1", "RESEARCH_SA05 RESEARCH_SA06 RESEARCH_SA07 RESEARCH_SA08 RESEARCH_SA08_C3_D031 "
     "RESEARCH_SA09 RESEARCH_SA10 RESEARCH_SA11 RESEARCH_SA12", "", "open"),
    ("S11", "sweep 3: RESEARCH_SA 2", "RESEARCH_SA14_SA19 RESEARCH_SA15 RESEARCH_SA17 RESEARCH_SA20 RESEARCH_SA21 "
     "RESEARCH_SA22 RESEARCH_SA22_run2 RESEARCH_SA23", "", "open"),
    ("S12", "Longue Marche 1", "LM1_GROUP_SCHEMES LM1_GROUP_SCHEMES_rerun_20261112 LM2_LOOP_EQUATIONS "
     "LM3_TEICHMULLER_TOWER LM3b_TEICHMULLER_PUSH LM4_FINITE_GROUP_ACTIONS LM4_SUCCESSOR LM5_MULTI_GALOIS_TOPOI LM_READERS",
     "", "open"),
    ("S13", "Longue Marche 2", "LM6_POINTS_AS_SECTIONS LM7_FERMAT_TOWER LM7_PUSH LM8_LIE_APPROXIMATIONS LM8_PUSH "
     "CYCLOTOMIC_KERNEL DELTA_ON_GT EXIT_TOWER EXIT_ONE_TYPE GT_TOWER_CHECK", "", "open"),
    ("S14", "anabelian and sections", "ANABELIAN_149_PUSH ANABELIAN_A1 ANABELIAN_A1_SUCCESSOR ANABELIAN_SUCCESSOR "
     "FLAGGED_149 FERMAT_SUCCESSOR SECTIONS_OVER_Q SECTION_GHOSTS PRETOT TOTEX", "", "open"),
    ("S15", "archive implementation runs", "IM01_1-6 IM02_6-9 IM03_9-12 IM04_13-16 IM06_33-45 IM07_45-57 IM08_57-64 "
     "IM21_1-133 IM22_133-162-6 DM01_1_001-160", "", "open"),
    ("S16", "archive second passes 1", "SP31 SP32 SP33 SP34 SP35 SP36 SP37 SP38 SP39 SP40 SP41 SP42", "", "open"),
    ("S17", "archive second passes 2", "SP43 SP44 SP45 SP46 SP47 SP48 SP49 SP50 SP51 SP52 SP53 SP54", "", "open"),
    ("S18", "archive second passes 3", "SP55 SP56 SP57 SP58 SP59 SP60 SP61 SP62 SP63 SP64 SP65 SP66", "", "open"),
    ("S19", "archive second passes 4", "SP67 SP68 SP69 SP70 SP71 SP72 SP73 SP74 SP75 SP76 SP77 SP78", "", "open"),
    ("S20", "archive second passes 5", "SP79 SP80 SP81 SP82 SP83 SP84 SP85 SP86 SP87 SP88 SP89 SP90", "", "open"),
    ("S21", "archive second passes 6", "SP91 SP92 SP93 SP94 SP95 SP96 SP97 SP98 SP99", "", "open"),
    ("S22", "Derivateurs 1", "BISITE CATHOT DER_FOLLOWUP DER_LOCALIZERS DER_READERS_20261112 FINMON FREX GALOIS INDLOCAL",
     "", "open"),
    ("S23", "Derivateurs 2", "PATHS POLES RESIDUE REVLOC S2COUNT STRATA TOTAL_ASPHERICITY TOTAL_EXACT_2_final_20261113 TOTEX2",
     "", "open"),
    ("S24", "S6", "Q03_DEPOSIT S6_01_INVARIANTS S6_02_FAMILY S6_02_PUSH S6_03_CDP S6_04_MAPS_MANIFOLDS S6_05_ARITHMETIC "
     "S6_06_BLIND S6_07_PAPER S6_09_PAPERS S6_10_PAPERS S6_SERIES_GRIND S6_SERIES_PUBLISH", "",
     "open (S6_SERIES_PUBLISH: the fork session 5c7e951b takes in its checkpoints; read its task note)"),
    ("S25", "papers, notes, outside inputs", "the posted Hexagon papers; T1, D3; claude_math_notes; the outside inputs "
     "(Hu, Cureton-Thorner, Mok-Zheng, Liu, Gao, OpenAI QRH)", "main", "open"),
]
with open(os.path.join(HERE, "PARTITION.tsv"), "w", encoding="utf-8", newline="\n") as f:
    f.write("slice\tprogramme\truns\towner\tstate\n")
    for s in SL:
        f.write("\t".join(s) + "\n")
runs = {r["run"] for r in csv.DictReader(open(r"~/Documents/field_experts/INTAKE_LEDGER.tsv", encoding="utf-8"),
                                         delimiter="\t") if r["kind"] == "research"}
covered = set()
for s in SL:
    for tok in s[2].split():
        covered |= {r for r in runs if r == tok or (tok.startswith("SP") and r.startswith(tok + "_"))}
print("slices:", len(SL), "| research runs:", len(runs), "| covered:", len(covered), "| missing:", sorted(runs - covered))
