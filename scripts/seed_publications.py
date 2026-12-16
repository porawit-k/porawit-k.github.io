"""One-off seed of data/publications.json from the December 2026 Google Site list.

Data taken from PubMed records (plus two non-PubMed items). Kept for reference;
the quarterly updater (update_publications.py) maintains the file from here on.
"""
import json, pathlib

P = []
def add(topic, authors, year, title, journal, volume="", issue="", pages="", doi="", pmid="", url="", note="", kind="article"):
    P.append(dict(topic=topic, authors=authors, year=year, title=title, journal=journal,
                  volume=volume, issue=issue, pages=pages, doi=doi, pmid=pmid,
                  url=url or (f"https://doi.org/{doi}" if doi else ""), note=note, kind=kind))

K = "Kamnoedboon, P."
# Implantology
add("implant", [K, "Thaqi, E.", "Nantanapiboon, D.", "Srinivasan, M."], 2027,
    "Air polishing as an adjunct to or replacement for conventional instrumentation in non-surgical peri-implantitis treatment: a systematic review and meta-analysis",
    "Journal of Dentistry", "176", "", "107125", "10.1016/j.jdent.2026.107125", "42901264")
add("implant", ["Srinivasan, M.", "Curado, T. F. F.", K, "Srisanoi, K.", "Leles, C. R.", "Papi, P.", "Romeo, U."], 2025,
    "Peri-implantitis and peri-implant oral malignancies: A systematic review and meta-analysis of diagnostic challenges and potential associations",
    "Journal of Dentistry", "160", "", "105773", "10.1016/j.jdent.2025.105773", "40300690")
add("implant", ["Srinivasan, M.*", K + "*", "Nantanapiboon, D.", "Papi, P.", "Romeo, U."], 2025,
    "Non-surgical management of peri-implantitis with photodynamic therapy: A systematic review and meta-analysis of clinical parameters and biomarkers",
    "Journal of Dentistry", "157", "", "105680", "10.1016/j.jdent.2025.105680", "40081730")
add("implant", ["Srinivasan, M.*", K + "*", "Papi, P.", "Romeo, U."], 2025,
    "Efficacy of non-surgical laser therapy for the management of peri-implantitis: A systematic review and meta-analysis",
    "Journal of Dentistry", "154", "", "105562", "10.1016/j.jdent.2025.105562", "39805490")
add("implant", ["Srinivasan, M.", K, "Angst, L.", "Müller, F."], 2023,
    "Oral function in completely edentulous patients rehabilitated with implant-supported dental prostheses: A systematic review and meta-analysis",
    "Clinical Oral Implants Research", "34", "Suppl 26", "196–239", "10.1111/clr.14068", "37750517")
add("implant", ["Schimmel, M.", "Araujo, M.", "Abou-Ayash, S.", "Buser, R.", "Ebenezer, S.", "Fonseca, M.", "Heitz-Mayfield, L. J.", "Holtzman, L. P.", K, "Levine, R.", "McKenna, G.", "Maniewicz, S.", "Matarazzo, F.", "Mattheos, N.", "Papaspyridakos, P.", "De Souza, A. B.", "Srinivasan, M.", "Stilwell, C.", "Weber, H. P."], 2023,
    "Group 4 ITI Consensus Report: Patient benefits following implant treatment in partially and fully edentulous patients",
    "Clinical Oral Implants Research", "34", "Suppl 26", "257–265", "10.1111/clr.14145", "37750516")
# Digital dentistry
add("digital", ["Pomthong, C.", "Rewthamrongsris, P.", "Osathanon, T.", K, "Prawatvatchara, W.", "Intarak, N.", "Gorwong, P.", "Srinivasan, M.", "Nantanapiboon, D."], 2026,
    "Does the anatomical design in additive manufacturing influence the fracture strength and monomer release of different 3D-printed crowns?",
    "Journal of Dentistry", "177", "", "107127", "10.1016/j.jdent.2026.107127", "42913993")
add("digital", ["Intarak, N.", "Prommanee, S.", "Somkana, S.", "Srijunbarl, A.", K, "Khan, A. S.", "Porntaveetus, T.", "Srinivasan, M."], 2026,
    "Comparative analysis of monomer elution, polymerization efficiency, mechanical properties and biocompatibility of 3D-printed provisional and permanent dental resins",
    "Journal of Dentistry", "175", "", "106833", "10.1016/j.jdent.2026.106833", "42285207")
add("digital", ["Nantanapiboon, D.", K, "Pianmee, C.", "Sinsareekul, C.", "Panitvisai, P.", "Srinivasan, M."], 2026,
    "Root canal taper and the accuracy of intraoral scanners for post space measurement: An in vitro study",
    "European Journal of Dentistry", "", "", "", "10.1055/s-0046-1827466", "42772344", note="Advance online publication")
add("digital", ["Penzenstadler, M.", "Intarak, N.", K, "Nantanapiboon, D.", "Suwanchaikasem, P.", "Porntaveetus, T.", "Srinivasan, M."], 2025,
    "In vitro analysis of composition profiles of resins for 3D printing of dentures",
    "Journal of Dentistry", "154", "", "105565", "10.1016/j.jdent.2025.105565", "39805495")
add("digital", ["Milisavljevic, I.*", K + "*,**", "Srinivasan, M."], 2025,
    "Survival analysis and prevalence of biologic and technical complications in fully edentulous patients rehabilitated with different modalities of complete dentures: A retrospective study in Zurich",
    "The International Journal of Prosthodontics", "38", "1", "64–75", "10.11607/ijp.8691", "39888936")
add("digital", ["Srinivasan, M.", "Handel, S.", "Bronzino, I.", K, "McKenna, G.", "Leles, C. R."], 2025,
    "Comparing analog and 3D measurements of vertical dimension in edentulous subjects",
    "Journal of Dentistry", "154", "", "105566", "10.1016/j.jdent.2025.105566", "39805493")
add("digital", ["Nantanapiboon, D.", K + "**", "Srinivasan, M."], 2024,
    "Impact of different lighting conditions on the tooth-shade selection using intra-oral scanners: An in-vitro study",
    "Heliyon", "10", "19", "e38870", "10.1016/j.heliyon.2024.e38870", "39435100")
add("digital", ["Srinivasan, M.", "Berisha, F.", "Bronzino, I.", K, "Leles, C. R."], 2024,
    "Reliability of a face scanner in measuring the vertical dimension of occlusion",
    "Journal of Dentistry", "146", "", "105016", "10.1016/j.jdent.2024.105016", "38679136")
add("digital", ["Mert, D.", K, "Al-Haj Husain, N.", "Özcan, M.", "Srinivasan, M."], 2023,
    "CAD-CAM complete denture resins: Effect of relining on the shear bond strength",
    "Journal of Dentistry", "131", "", "104438", "10.1016/j.jdent.2023.104438", "36717051")
add("digital", ["Srinivasan, M.", "Chien, E. C.", "Kalberer, N.", "Alambiaga Caravaca, A. M.", "Castelleno, A. L.", K, "Sauro, S.", "Özcan, M.", "Müller, F.", "Wismeijer, D."], 2022,
    "Analysis of the residual monomer content in milled and 3D-printed removable CAD-CAM complete dentures: an in vitro study",
    "Journal of Dentistry", "120", "", "104094", "10.1016/j.jdent.2022.104094", "35301079")
add("digital", ["Srinivasan, M.", K, "McKenna, G.", "Angst, L.", "Schimmel, M.", "Özcan, M.", "Müller, F."], 2021,
    "CAD-CAM removable complete dentures: A systematic review and meta-analysis of trueness of fit, biocompatibility, mechanical properties, surface characteristics, color stability, time-cost analysis, clinical and patient-reported outcomes",
    "Journal of Dentistry", "113", "", "103777", "10.1016/j.jdent.2021.103777", "34400250")
add("digital", ["Gruber, S.", K, "Özcan, M.", "Srinivasan, M."], 2021,
    "CAD/CAM complete denture resins: An in vitro evaluation of color stability",
    "Journal of Prosthodontics", "30", "5", "430–439", "10.1111/jopr.13246", "32864812")
add("digital", ["Srinivasan, M.", "Kalberer, N.", K, "Mekki, M.", "Durual, S.", "Özcan, M.", "Müller, F."], 2021,
    "CAD-CAM complete denture resins: an evaluation of biocompatibility, mechanical properties, and surface characteristics",
    "Journal of Dentistry", "114", "", "103785", "10.1016/j.jdent.2021.103785", "34419480")
# Gerodontology
add("gero", [K, "Spyraki, F.", "Thomson, W. M.", "Srinivasan, M."], 2026,
    "A systematic review and meta-analysis of the global prevalence of dry mouth in older adults",
    "Gerodontology", "43", "3", "383–402", "10.1111/ger.70076", "42144904")
add("gero", ["Spirig, L.", "Srisanoi, K.", K, "Srinivasan, M."], 2025,
    "Efficacy of topical treatments for xerostomia in older adults: a systematic review and meta-analysis",
    "Journal of Dentistry", "163", "", "106188", "10.1016/j.jdent.2025.106188", "41138999")
add("gero", ["Suwannapong, N.", "Chantarangsu, S.", K, "Srinivasan, M.", "Pianmee, C.", "Bunsong, C.", "Sivavong, P.", "Nantanapiboon, D."], 2025,
    "Effect of different protocols in preventing demineralization in irradiated human enamel, in vitro study",
    "BMC Oral Health", "25", "1", "46", "10.1186/s12903-024-05404-1", "39780133")
# Biomaterials
add("bio", [K, "Rujiraprasert, P.", "Singthong, T.", "Osathanon, T.", "Makornpan, C.", "Pianmee, C.", "Monmaturapoj, N.", "Nantanapiboon, D."], 2026,
    "Efficacy of fluoride toothpaste fortified with micro- and nano-hydroxyapatite on remineralization and surface roughness of synthetic enamel",
    "Clinical and Experimental Dental Research", "12", "5", "e70471", "10.1002/cre2.70471", "42829978")
add("bio", ["Maevskaia, E.", "Guerrero, J.", "Ghayor, C.", "Bhattacharya, I.", K, "Weber, F. E."], 2026,
    "Identification of an optimal gyroid microarchitecture of 3D-printed hydroxyapatite bone substitutes for vertical bone augmentation and osteoconduction",
    "Biomolecules", "16", "7", "974", "10.3390/biom16070974", "42509768")
add("bio", ["Saingern, S.", "Monmaturapoj, N.", "Sinsareekul, C.", K, "Osathanon, T.", "Srinivasan, M.", "Chivatxaranukul, P.", "Singthong, T.", "Makornpan, C.", "Nantanapiboon, D."], 2025,
    "The comparison of physicochemical and bioactivity properties of different nanoparticles modified calcium silicate-based cement",
    "BMC Oral Health", "25", "1", "1335", "10.1186/s12903-025-06660-5", "40826453")
add("bio", [K], 2025,
    "Aging in the context of pulp regeneration: An analysis of age-related changes in dental pulp cells, exosomes, and root dentin",
    "Doctoral dissertation, University of Zurich", doi="10.5167/uzh-276569", kind="thesis")
# Miscellaneous
add("misc", ["Li, Q.", "Zhang, D.", "Lei, S.", "Zhao, X.", "Li, W.", K, "Dong, J.", "Li, S."], 2024,
    "XIMAGENET-12: An explainable visual benchmark dataset for model robustness evaluation",
    "CVPR 2024 Workshop SynData4CV", url="https://openreview.net/forum?id=4tbbxtGwou", kind="conference")
add("misc", ["Jiang, C. M.", "Duangthip, D.", "Auychai, P.", "Chiba, M.", "Folayan, M. O.", "Hamama, H. H. H.", K, "Lyons, K.", "Matangkasombut, O.", "Mathu-Muju, K. R.", "Mathur, V. P.", "Mei, M. L.", "Morgan, M.", "Poolthong, S.", "Rahul, M.", "Srinivasan, M.", "Takahashi, T.", "Yaklai, S.", "Zhang, S.", "Zou, X. C.", "Chu, C. H.", "Lo, E. C. M."], 2021,
    "Changes in oral health policies and guidelines during the COVID-19 pandemic",
    "Frontiers in Oral Health", "2", "", "668444", "10.3389/froh.2021.668444", "35048011")

RECENT = {"10.1016/j.jdent.2026.107125", "10.1016/j.jdent.2026.107127", "10.1002/cre2.70471", "10.1055/s-0046-1827466"}
for p in P:
    p["added"] = "2026-12-16" if p["doi"] in RECENT else "2026-08-01"
out = pathlib.Path(__file__).resolve().parent.parent / "data" / "publications.json"
out.write_text(json.dumps(P, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(P), "publications written")
