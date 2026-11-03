---
id: 2026-weerasinghe-systematic-process-for-design-and-manufacturing-of
title: "Systematic process for design and manufacturing of ergonomic handles for para-table tennis: a case study"
category: computational_design_prior_work
year: "2026"
authors: "Sachintha Alwis Weerasinghe; Mojtaba Mohammadalizadeh; Marko Kasurinen; Grzegorz Orzechowski; Aki Mikkola"
doi: "10.1038/s41598-026-70168-3"
url: "https://doi.org/10.1038/s41598-026-70168-3"
status: saved
source_type: ocr
source_file: "../../corpus/04_computational_design_prior_work/ocr/2026-weerasinghe-systematic-process-for-design-and-manufacturing-of.md"
mit_link: "https://libproxy.mit.edu/login?url=https://doi.org/10.1038/s41598-026-70168-3"
topics: [gripping, additive-manufacturing, weight-mass, survey-interview, dexterity-impairment, opening, dispensing, user-trial, finite-element, parametric-design, machine-learning]
cites: []
cited_by: []
related: [2025-unegbu-ergonomic-redesign-of-farm-tools-to-reduce, 2017-wolniakowski-task-and-context-sensitive-gripper-design-learning, 2025-saglam-design-and-evaluation-of-a-hand-anatomy-based-3d-printed, 2019-yoo-development-of-3d-printed-myoelectric-hand-orthosis-for, 2024-kremer-constrained-trajectory-optimization-and-force-control-for, 2019-tong-low-cost-sensor-integrated-3d-printed-personalized-prostheti, cambridge-idtoolkit-pdf, cambridge-countering-design-exclusion-linked-idtoolkit]
---
# Systematic process for design and manufacturing of ergonomic handles for para-table tennis: a case study

Scientific Reports

ARTICLE | Article in Press

# Systematic process for design and manufacturing of ergonomic handles for para-table tennis: a case study

Sachintha Alwis Weerasinghe  · Mojtaba Mohammadalizadeh  · Marko Kasurinen **Grzegorz Orzechowsk**[**i**](http://orcid.org/0000-0002-3252-1236)  **· Aki Mikkola**

Received: 18 May 2026 / Accepted: 1 September 2026 © The Author(s) 2026

## Abstract

Wheelchair table tennis serves as an affordable and accessible means of enhancing the physical and psychological well-being of individuals with tetraplegia; however, limited hand mobility and grip strength continue to constrain performance. To address these issues, this study presents a systematic, end-to-end workflow for designing and manufacturing customized, competition-legal table tennis handles tailored to tetraplegic athletes, evaluated through a single-athlete feasibility case study rather than a clinical or sports-performance validation. The process integrates hand geometry capture, computer-aided design (CAD) refinement through iterative additive prototyping, and final fabrication using optimized materials and surface finishing. To evaluate the effectiveness of the proposed approach, a case study was conducted comparing an athlete’s performance using the old and new handles in terms of accuracy, control, and overall playing performance. In this single-athlete case study, successful shots showed roughly 𝟐𝟐𝟐𝟐𝟐𝟐 the odds of success with the new handle across drills. As a proof-of-concept evaluation, these findings are preliminary and indicate an association observed in one athlete, not a demonstrated causal effect, and are not intended to generalise to tetraplegic players more broadly. The customized handle was also reported by the athlete to be more comfortable and easier to use.

**Keywords** Tetraplegia · Sports engineering · Wheelchair · 3D printing · Table tennis

## Introduction

Spinal cord injury (SCI) can lead to tetraplegia^1, resulting in loss of hand function and frequent wheelchair use, which in turn affect daily living and well-being^2,3. Regular participation in sports helps counter the negative physical and psychosocial effects of SCI^4, and table tennis (TT) stands out for its low cost and accessibility^5. In the Paralympics-where sport both showcases ability and shapes public attitudes, table tennis ranks as the third-largest sport and is practiced in over 100 countries^6,7. To ensure fair play, wheelchair athletes in Paralympic table tennis competitions, are classified into classes 1–5, with rules that largely mirror standard table tennis but include minor adjustments, especially for service^8,9. However, a practical barrier remains: many tetraplegic players cannot grip a handle unaided and rely on straps or bandages, which add weight, restrict movement, cause discomfort, and

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">This Article in Press is shared early to give you faster access to new research. It is citable and carries a permanent DOI. The final edited version will replace it automatically.</span></small>

Check for updates

Scientific Reports

[https://doi.org/10.1038/s41598-026-70168-3](https://doi.org/10.1038/s41598-026-70168-3)

Published online: 08 September 2026

scientific reports

Article in Press

https://doi.org/10.1038/s41598-026-70168-3

allow the bat to rotate, necessitating repeated readjustment during play. A national-team athlete exemplifies this problem: a sports bandage, despite ad-hoc tweaks still lets the bat gradually rotate and must be loosened and reset between points. These realities motivate efforts to create a systematic process for designing and manufacturing customized ergonomic handles for para TT.

Early attempts to enable tetraplegic athletes to play TT relied on low-tech adaptations. Slatter and Gibb (1979)^10 described a leather glove with Velcro straps that replaced the cumbersome practice of bandaging the bat to the hand, offering a quicker and lighter solution. Nearly two decades later, Taktak introduced a more sophisticated design: an adjustable bat head mounted on a ball-and-socket joint, used together with an elasticated glove, which expanded the range of available strokes, both relied heavily on glove- or strap-based retention and offered limited dynamic adaptability during play. Today, commercial products such as the ’Angled Aid’ from the Active Hands Company provide angled gripping support through straps and cuffs. However, this product, too, follows the same fundamental principle of securing the racket externally rather than integrating handles and control into the bat design itself. The reliance on decades-old concepts underscores the relative lack of innovation in this area.

Beyond table-tennis-specific aids, a broader literature on assistive gripping and ergonomic rehabilitation devices is relevant. Adaptive gripping systems range from passive universal cuffs and strap-based holders to actuated soft-robotic gloves that restore grasp^2. These approaches generally secure or augment the hand around an unmodified implement, prioritizing retention over the fine-motor, haptic interaction required in racket sports. By contrast, the present work integrates the gripping interface into the implement itself, aiming to preserve the force and vibration transmission (“feel”) that external-retention devices tend to attenuate.

Beyond legacy approaches, recent additive manufacturing (AM) work across sports equipment shows how scan-to-print customization, mechanical tailoring, and embedded sensing can transform user–equipment interfaces. However, most of this progress has clustered in footwear and protective gear rather than hand–racket handles. For example, AM mouthguards produced in thermoplastic polyurethane (TPU) achieved lower peak force and impulse at high-impact energies than thermoformed (ethylene-vinyl acetate) EVA, demonstrating performance gains from material/process selection and geometry control^12. Embedded shock sensors have also been printed directly into TPU helmet liners to monitor impacts, demonstrating the feasibility of integrating sensing and structure within sports equipment^13. In footwear, scan-driven processes have enabled customized TPU soles with finite-element optimization and validated antiskid performance, illustrating rapid, repeatable personalization^14.

Reviews and case studies have highlighted AM’s role in accelerating prototyping and enabling mass customization, yet also note ongoing challenges with materials and scalability, and the limited focus on fine-motor, haptic control surfaces such as racket handles^15,16. Key sources further note that bats, clubs, and rackets are defined by integrated design and material behavior plus force/vibration flow—areas where strap-ons fall short^17. Recent works on AM has reinforced both the maturity of scan-to-print workflows and the opportunity to extend the approach to integrated, ergonomic para-table-tennis handles^18. Given advances in manufacturing and customization, there is a clear opportunity to develop a modern, ergonomic handle solution that provides repeatable results and moves beyond relying on simple straps or gloves. Such a design would enable tetraplegic athletes to grip securely and interact more naturally, gaining the fine touch essential in competitive para-TT; in this case study, additive manufacturing primarily serves prototyping, while final parts are CNC-machined balsa (Section 3).

Although the constituent techniques are established, the contribution of this work lies in their integration to address a need the existing literature does not cover: an ITTF-legal handle built into the bat itself, for tetraplegic players who cannot grip unaided, developed through an athlete-in-the-loop process and a haptics-driven material choice (solid CNC-machined balsa within an 80 g mass budget). This differs both from external strap, cuff and glove aids, which retain an unmodified racket against the hand, and from existing scan-to-print work, which has centred on footwear and protective equipment rather than on fine-motor control surfaces. The present study reports this workflow together with a first, single-athlete feasibility evaluation.

The aim of this study was to develop a systematic process for the design and manufacture of a custom TT han dle that provides freedom of movement while remaining lightweight, and comfortable. To achieve this objective,

scientific reports

Scientific Reports

https://doi.org/10.1038/s41598-026-70168-3

Article in Press

a customized TT handle was developed for a Paralympic athlete. To assess its impact, a case study was conducted to evaluate the effect of the custom handle on the player’s performance. This study began in direct response to a request from this athlete to address his specific equipment limitation. Given the time-sensitive demands of his competitive career, the work was scoped as a single-case feasibility study. A simple statistical analysis indicated that higher performance was associated with the new handle in this case; these results are preliminary. The process developed in this study may be expanded to other tetraplegic TT players or adapted for individuals with tetraplegia in other contexts. While the underlying workflow is intended to be adaptable in principle, the present study constitutes a single-athlete feasibility case study; extending these outcomes to other tetraplegic TT players would require validation across a larger and more heterogeneous sample.

## Problem definition and design rationale

This section explores the present solutions to solve the problem of the non-ergonomic TT bat handle, limitations, and need for new solutions, and finally the success criteria for this project.

## User needs

The needs of the athlete were identified through extensive interviews and prolonged observation of athlete’s performance over hours of play. Building on these inputs, the design prioritizes improved blood flow to the hand and fingers; this is inferred from reduced clamping force and athlete-reported comfort, not measured instrumentally (see Limitations). While the new solution does not specifically address the fixation of the handle to the hand of the tetraplegic athlete, it complements the existing bandage approach employing significantly less force to secure the bat. To support comfort during longer sessions, the solution also aims to reduce pain from holding the bat for longer periods by providing soft padding at key handle areas to lessen sharp pressure points on the palm. For control and repeatability, the handle provides consistent and repeatable alignment of the fingers in the handle using custom contours that match the biological contour of the athlete’s palm, thus eliminating bat rotation within the palm during game play. Finally, to preserve performance characteristics, the design avoids disruptions to the effective play area of the rubber on the bat.

## Functional requirements

The final product is expected to satisfy three core functional requirements. First, it must achieve a high strengthto-mass ratio, minimizing mass without compromising strength. Second, it must provide dent resistance so the handle can withstand accidental drops onto the floor and table; this is especially relevant when an athlete reaches far into the table and may only recover by briefly resting the bat on the tabletop. Third, to preserve haptic feedback and control, the design must ensure solid transmission of forces (feel): the custom handle should be solid, not hollow, and ideally mimic the blade material so that even minute forces are transmitted from the rubber to the user’s hand via the handle, as the concept of “feeling” and “sound”^19 are crucial in TT. The extent to which this requirement is met is, in the present study, assessed qualitatively via athlete feedback rather than instrumented vibroacoustic measurement (see Limitations).

## Constraints

Constraints linked to the mass of the customized handle do not exist from the ITTF (International Table Tennis Federation). It should be noted that professional TT athletes are extremely sensitive to changes in the mass of their equipment, especially the handle. In this case, a strict maximum mass of 80 grams for the customized bat (excluding rubbers) was set as requested by the athlete. The new bat must adhere to the relevant ITTF guidelines

Scientific Reports

scientific reports

Article in Press

https://doi.org/10.1038/s41598-026-70168-3

to be utilized in international competitions. ITTF regulations permit players to add material to the handle to shape it for easier holding (Law $2 . 4 . 4 ) ^ { 2 \hat { 0 ) } }$ , and the finger area nearest the handle may be covered with any material, provided it does not affect the playing surfaces. Additionally, between games players typically leave the racket on the table, but if it is strapped to the hand, umpires must allow the player to keep it on. This framework allows for the design of adaptive handles for tetraplegic athletes, as long as the core surface and thickness rules are respected.

## Success criteria

The measure of success for this project is found in three key areas: first, the satisfaction of the athlete and the coach, second, quantitative evaluations of the old handle vs the new one; and finally the effectiveness of the design and manufacturing process. Satisfaction was assessed through ongoing, informal feedback from the athlete and coach, not a structured questionnaire.

## Design and manufacturing methods

The following sections describe the process in detail. Figure 1 provides an overview of the design and manufacturing process. We use “systematic” for a defined, repeatable sequence of steps (Fig. 1), not a fully automated one; some steps require skilled intervention, but the documented sequence and recorded parameters make it reproducible.

The process began by capturing the contours of the athlete’s hand into a digital format. The athlete’s palm contours were captured by squeezing air?drying modeling clay positioned around the bat handle using a removable jig. The jig design incorporated various design considerations such as fast setup, easy removal for post-processing steps and repeatability. A few key points to note are that the jig must allow for the existing racket to be present

Fig. 1 Systematic process for design and development of the customized ergonomic handle.

scientific reports

Scientific Reports

https://doi.org/10.1038/s41598-026-70168-3

Article in Press

during the imprinting process to allow the athlete to adjust their grip to the optimum position. The dummy blade could be pulled out of the clay billet after the clay had dried and contracted. The cavity created in this process will be used as a visual reference within the mesh modeling software to make the cutout for the handle of the racket for integration. Refer to Fig. 2a and b.

Once the clay molds have dried, the surface must be lightly hand-sanded to a semi-smooth finish to remove anomalies on the surface. This step greatly reduces the effort required after the model is 3D scanned as manual removal of surface anomalies is more efficient than processing it on digital software. As the next step, a commercial 3D scanner with the capability to output mesh file formats was used for scanning the handles.

Each clay mold was 3D?scanned with a commercial 3D scanner (FreeScan UE Pro; 0.02mm accuracy) to generate watertight polygon meshes (e.g., STL/OBJ format).

For the purposes of digital integration, a custom model of the athlete’s TT blade was imported into Blender V4.1 and Boolean subtraction created an internal cavity that mates the handle to the blade while preserving the rubber playing surfaces and overall thickness rules. Alignment features and machining allowances were added to facilitate workholding and adhesive bond lines during assembly. Sculpting tools were used to smooth local irregularities, add or relieve material in zones identified by the athlete (comfort/pressure points), and to define a target accuracy on the order of ±1 mm—adequate for soft?tissue conformity while tight enough to ensure repeatable alignment.Conformity was spot-checked against the CAD model, without full metrological validation (see Limitations). Mesh sculpting was used because local, organic shape edits are faster and more controllable on polygon meshes than in parametric CAD. In mesh editing, material can be added to areas of the handle which require more feel and reduced from areas which interfere with game play. Material to be added or removed is determined by communication with the athlete. Edits in the comfort zones were guided directly by athlete feedback and are therefore athlete-specific rather than parameterized. A cylindrical reference derived from the original handle was used to set the rotational orientation of the hand relative to the blade. The handle model was split into left/right halves for fabrication. Refer to Fig. 3a and b.

The next step involves 3D printing and use of the mesh model to determine the optimal configuration of the blade-handle orientation prior to final manufacturing. Several 3D printed prototypes (custom handle + dummy blade) that had been adjusted on pitch and yaw angles were shipped to the athlete to determine the preferred configuration. On confirmation, the particular configuration was frozen for manufacturing. The 0∘, 5∘, 10∘ increments were chosen to bracket a practical preference range, not from a literature standard, as none exists for this population.

Machining was performed on a Tormach 1100MX 4-axis mill with a microARC 4th-axis spindle and automatic tool changer, using Autodesk Fusion 360 for CAM. The handle (58 mm × 34 mm × 94 mm) was machined from lightweight balsa stock cut to 60 mm × 40 mm × 130 mm; the extra length accommodated a short wooden axle glued into a drilled hole at one end to enable mounting in the 3-jaw headstock chuck of the 4th axis. Roughing used a rotary-pocket strategy with an 11 mm flat end mill to remove bulk material efficiently, and finishing used a rotary-parallel strategy with a 10 mm ball end mill (5 mm radius) at a 2.5 angular stepover, which gave the

Fig. 2 Molding process for the customized handle. (a) The 3D printed molding jig. (b) Molding jig with clay is loaded into the athlete’s hand.

Scientific Reports

scientific reports

Article in Press

https://doi.org/10.1038/s41598-026-70168-3

Fig. 3 3D printed prototypes manufactured to determine the optimal configuration. (a) 3D printed handles with various pitch angles: 0∘, 5∘, and 10∘ (b) The adjusting mechanism for relative yaw between the blade and handle.

desired surface finish; an initial 1 mm axial-continuous stepover was rejected because sharp edges in the handle geometry caused path discontinuities and unexpected tool movements. Because balsa is soft and deforms under excessive tool pressure, toolpaths were tuned to minimise cutting load rather than to optimise speed: feeds of 2000-2500 mm/min were suitable, with depth of cut varied to suit local geometry. The complex geometry, fine stepover, and 4th-axis motion produced g-code of nearly 30,000 lines, which the post-processor and mill handled without issue and maintained a minimum accuracy of ±1 mm. Cutting parameters were established empirically and refined iteratively by inspecting part quality; balsa’s softness tolerated a wide parameter window, so only minor fine-tuning was needed. After milling, each half was separated from the stock with a band saw and finished by hand sanding. The resulting parts from the CNC milling are shown in Fig. 4a.

The next stages of the process involves marriage of the blade and the machined halves. The blade (straight?handle variant) was locally flattened to accept the handle halves. Halves were bonded to the blade using water?based woodworking adhesive with D3 rating . Minor gaps were filled with a balsa?dust/adhesive mixture to maintain aesthetic and density characteristics. After curing, the assembly was sanded and sealed with multiple thin coats of polyurethane^23 to harden the balsa surface and improve durability. Polyurethane treatment of only the new handle is sufficient for durability as the other parts of the bat are off-the-shelf and competition ready.

Based on the athlete’s feedback, selected external regions were overlaid with a layer of compliant soft touch material to reduce point pressures without impeding feedback or control. Zones were marked directly on a 3D?printed mock?up, then transferred to the final part and bonded with contact adhesive. Contact adhesives provide good adhesion and ease of application of the flexible soft touch material onto the organic contours of the handle without the need for special clamps. When choosing the soft touch material, it is important to choose one that has suitable hardness, resistance to abrasion and sweat over the lifetime of the handle. In the case of this project a EPDM (ethylene propylene diene monomer)24 rubber of 50 Shore 00^25 hardness was chosen. This was selected from candidates of varying hardness on athlete-reported comfort without dampening feedback, rather than instrumented metrics (see Limitations). This step is optional and athlete?specific. The application of the soft touch material is the last step in the manufacturing process of this customized TT handle. Figure 4b shows a variety of soft touch samples that were sent to the athlete to obtain approval for use.

Figure 4c shows a photo of the handles produced with the design and manufacturing process being held. Professional TT athletes generally switch between multiple rubbers at each competition to maintain optimal playing characteristics. TT rubbers were not attached to the blade to allow the athlete to fully customize their play. Fig ure 4d shows multiple copies of the handle made at the athlete’s request to aid daily play and competition. The mass of the blade and the custom handle had a combined mass as 74.4 ± 2.8 g (range 70g-77g, 𝑛𝑛 𝑛 5), measured to a precision of 0.1 g.

scientific reports

Scientific Reports

https://doi.org/10.1038/s41598-026-70168-3

Article in Press

Fig. 4 Stages of manufacturing. (a) The machined halves of the custom handle. (b) Variety of soft-touch materials were tested; From left to right: craft foam, EPDM foam, sheep’s wool,felt fabric. (c) The final product being held. (d) Copies of the handle produced for professional use.

## Case study

A case study investigated the effect of the custom-made handle on an athlete’s performance. Participants were the intended user of the handle, a 38 year old right-handed athlete with tetraplegia (eight years of table-tennis experience; member of a national Paralympic team at the time of testing), and his coach (35 years of professional wheelchair table-tennis coaching experience). The athlete required no assistance to adjust or securely hold the custom handle.

Ethical approval was obtained from the Ethical Committee of LUT University (approval ID: 284/13.02.02/2025). All procedures followed the Declaration of Helsinki and relevant LUT University guidelines. Written informed consent was obtained from all participants. As both the athlete and coach helped design the case study procedures, they were already familiar with them before formal testing and consent.

Trials were conducted at the athlete’s regular training facility to ensure environmental familiarity. The blade and rubber type were held constant, so the conditions differed mainly in the handle (bandage vs. integrated handle); combined mass averaged 74.4g. Mass distribution and inertia were not measured (see Limitations). A Butterfly Amicus Advance robot was used when consistent ball delivery was required. Because the training table remained in general use between sessions, the robot’s settings and position could not be left in place or saved to memory. The full configuration was photographed after the first session and manually restored before the second. The coach supervised the procedure. Two cameras recorded the trials. A GoPro Hero 11 Black was mounted overhead on a custom rig, 3 m above the table, looking straight down, the orientation required by the

Scientific Reports

scientific reports

Article in Press

https://doi.org/10.1038/s41598-026-70168-3

homography-based coordinate extraction used in post-processing. A single GoPro was used due to availability, chosen for its image quality, frame rate, and remote monitoring. A Dell Pro WB5023 served only as a documentation camera and was not used in the quantitative analysis. (see Fig. 5a and b). Data collection spanned two sessions of about three hours each, separated by at least 48 hours.

Testing was confined to one week so the athlete’s skill level stayed consistent, since a longer gap risked confounding from skill development or adaptation to the new handle. The 48-hour gap allowed recovery. Schedule and content were planned with the athlete and coach to fit his normal training session length given his competition and travel commitments. Before each session, the athlete completed his own established warm-up routine under his coach’s supervision, not scripted or timed by the research team, to respect his comfort and familiarity with his preparation. The same arrangement was followed on both days.

The standardized drill was performed with the old handle on Day 1 and repeated identically with the new handle on Day 2. Handle condition is therefore confounded with test order and day, so learning, familiarisation, fatigue and day-to-day variation cannot be separated from any effect of the handle (see Limitations). Because para-table-tennis performance indicators (e.g., stroke type, impact position, and action outcome) depend on individual impairment-related movement constraints^7,8, test movements were selected jointly by the athlete and coach, focusing on impact location and action outcome. As no standardized protocol exists to precisely assess para-table-tennis performance, this method was used to statistically compare the two handle designs across three categories—accuracy, control, and the “Try-to-Win” test^5—based on video analysis. This three-category structure follows a scoping review of para-table-tennis assessment methods^5, and the focus on impact location and outcome reflects indicators from the broader table tennis literature^3. Lacking a validated standard, specific serves, zones, and scoring weights were defined with the athlete and coach to reflect his competitive play.

Tests followed a fixed order each session: accuracy, then control, then Try-to-Win. The accuracy test doubled as a physical warm-up, control followed once the athlete could focus on returning served balls, and Try-to-Win, a supplementary measure, came last. The order was the same on both days.

For the accuracy test, six serve types were evaluated. After warm-up rounds for each serve type, the athlete performed ten repetitions per serve for three sets, with rest between sets to reduce fatigue effects. The six serves were long forehand topspin and no-spin delivered to three target directions: down the line, to the middle, and across the table. The athlete aimed for the designated target zones (A1-A6, see Fig. 5c) to maximize the score defined for each serve type (see Table 1). Target zones for the accuracy test were defined with the athlete and coach to reflect realistic outcomes for the long serves tested. The area near the net was excluded, consistent with ITTF Statutes, Article $2 . 9 . 1 . 5 ^ { 2 6 }$

Fig. 5 Testing setup for the case study. (a) Schematic of the camera placements, with the overhead camera 3 m above the table. (b) Camera placements during the tests. (c) Target zones A1–A6 for the accuracy test, viewed from above; the net lies along the upper edge. (d) Target zones C1–C6 for the control test, together with the robot service trajectories (10∘ forehand, −10∘ backhand). Zone scores are given in Table 1.

a

b

scientific reports

Scientific Reports

https://doi.org/10.1038/s41598-026-70168-3

Article in Press

Table 1 Score allocation based on the ball impact area for accuracy test and control test.

<table><tbody><tr><td colspan="8">a. Accuracy test</td></tr><tr><td>Condition</td><td>Miss</td><td>ZoneA1</td><td>A2</td><td>A3</td><td>A4</td><td>A5</td><td>A6</td></tr><tr><td>Long FH^1 Topspin Down the Line</td><td>0</td><td>0</td><td>20</td><td>100</td><td>0</td><td>10</td><td>50</td></tr><tr><td>Long FH Topspin Middle</td><td>0</td><td>20</td><td>100</td><td>20</td><td>10</td><td>50</td><td>10</td></tr><tr><td>Long FH Topspin Across Table</td><td>0</td><td>100</td><td>20</td><td>0</td><td>50</td><td>10</td><td>0</td></tr><tr><td>Long FH Nospin Down the Line</td><td>0</td><td>0</td><td>20</td><td>100</td><td>0</td><td>10</td><td>50</td></tr><tr><td>Long FH Nospin Middle</td><td>0</td><td>20</td><td>100</td><td>20</td><td>10</td><td>50</td><td>10</td></tr><tr><td>Long FH Nospin Across Table</td><td>0</td><td>100</td><td>20</td><td>0</td><td>50</td><td>10</td><td>0</td></tr><tr><td>b. Control test</td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr><tr><td>Condition</td><td>Miss</td><td>ZoneC1</td><td>C2</td><td>C3</td><td>C4</td><td>C5</td><td>C6</td></tr><tr><td>Forehand return</td><td>0</td><td>100</td><td>0</td><td>50</td><td>0</td><td>20</td><td>0</td></tr><tr><td>Backhand return</td><td>0</td><td>0</td><td>100</td><td>0</td><td>50</td><td>0</td><td>20</td></tr></tbody></table>

Scores are allocated based on the ball impact area; “Miss” indicates the ball did not land in any scoring zone.

^1FH denotes forehand.

To assess control performance, the athlete returned balls using forehand, backhand, and special return techniques^5. For forehand and backhand returns, the robot served at 11 m/s and 30 balls/min, with trajectory angles of 10∘ (forehand) and −10∘ (backhand) (see Figure 5d). The athlete aimed to return the ball to the designated target zones (C1-C6, see Figure 5d) to maximize the score (see Table 1). For the special return, the objective was to return the ball so that it bounced back onto the player’s side after landing on the opposite side; scoring was 100 for success and 0 for a miss. Balls for the special return were delivered manually by the coach to three locations: forehand corner, backhand corner, and middle, with ten repetitions per location.

Score values reflect each zone’s proximity and side correctness relative to the target. In the accuracy test, scores decrease from 100 at the target zone to 50, 20, 10, and 0 with distance and side mismatch. In the control test, the three zones on the non-corresponding side were scored 0, and the remaining three were scored 100, 50, and 20 by decreasing distance from the net.

The ’Try-to-Win’ test combined accuracy and control; the player had to win a series of rallies against a human opponent. The para-athlete was instructed to perform at their best in a simulated TT match against their coach. Each set was played to 11 points or more, with a minimum two-point lead required to win, and the first player to win three sets was declared the overall winner of the test. This test was included as a supplementary, exploratory measure under realistic conditions, not a controlled comparison.

The results were recorded, and VLC 3.0.21 was used to analyze the recordings through both sound and visual assessments. Additionally, the videos were slowed down to 0.06× speed, and their contrast was increased to visually approximate the impact locations by observing the ball’s shadow on the table and the changes in its trajectory. Sound, together with the slowed footage, confirmed ball contact (a hit versus a complete miss), while the visually observed location determined the scoring zone. Net contacts could not reach a scoring zone and were classified as misses by definition. All classification was performed by a single rater (one of the authors), who was aware of which handle condition each recording corresponded to; no second rater was used, so inter-rater reliability could not be estimated. Microsoft Excel version 2507 was used to document the numerical results, and MATLAB R2025B was used to generate figures showing the impact locations for each movement. After identifying the approximate impact frame in VLC, each frame was processed with a custom MATLAB tool: the rater selected four known table reference points to compute a homography converting pixel to real-world coordinates, then selected the ball’s impact location, scored automatically against fixed zone definitions. This separates the perceptual task of frame identification from the scoring itself, applied identically to every shot.

The results were subjected to a simple statistical analysis to provide a holistic overview. Each condition’s Weighted Performance Score (WPS) was calculated as the sum of zone-based scores (Table 1) across all trials,

Scientific Reports

scientific reports

Article in Press

https://doi.org/10.1038/s41598-026-70168-3

divided by the maximum possible total and expressed as a percentage; WPS is reported in Table 2 as a descriptive measure of shot placement quality. Within a given condition k, the odds of success was defined as successes divided by failures. The odds ratio $\theta _ { k } ^ { \stackrel { \sim } { 2 7 } }$ compared those odds between the new and old handles. Equations 1, 2 and 3 present this calculation procedure.

$$
o _ {N k} = \frac {s _ {N k}}{f _ {N k}}\tag{1}
$$

Table 2 Numerical results for the comparison between the old and new handles. a. Accuracy test. b. Control test, forehand and backhand returns. c. Control test, special returns. d. “Try to Win” test.

| Condition Handle | Miss | Zone |  |  |  |  |  | WPS1 (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  |  | A1 | A2 | A3 | A4 | A5 | A6 |  |
| Long FH^2 Topspin Down the Line Old | 4 | 0 | 0 | 25 | 0 | 0 | 1 | 85.0 |
| New | 2 | 0 | 0 | 27 | 0 | 0 | 1 | 91.7 |
| Long FH Topspin Middle Old | 2 | 4 | 23 | 0 | 0 | 1 | 0 | 81.0 |
| New | 2 | 0 | 28 | 0 | 0 | 0 | 0 | 93.3 |
| Long FH Topspin Across Table Old | 4 | 26 | 0 | 0 | 0 | 0 | 0 | 86.7 |
| New | 2 | 27 | 0 | 0 | 1 | 0 | 0 | 91.7 |
| Long FH Nospin Down the Line Old | 4 | 0 | 0 | 24 | 0 | 0 | 2 | 83.3 |
| New | 1 | 0 | 0 | 23 | 0 | 0 | 6 | 86.7 |
| Long FH Nospin Middle Old | 2 | 2 | 25 | 0 | 0 | 1 | 0 | 86.3 |
| New | 0 | 1 | 29 | 0 | 0 | 0 | 0 | 97.3 |
| Long FH Nospin Across Table Old | 7 | 22 | 0 | 0 | 1 | 0 | 0 | 75.0 |
| New | 2 | 28 | 0 | 0 | 0 | 0 | 0 | 93.3 |

## b. Control: Forehand and Backhand

<table><tr><td rowspan="2">Condition</td><td rowspan="2">Handle</td><td rowspan="2">Miss</td><td colspan="6">Zone</td><td rowspan="2">WPS (%)</td></tr><tr><td>C1</td><td>C2</td><td>C3</td><td>C4</td><td>C5</td><td>C6</td></tr><tr><td rowspan="2">Forehand Return</td><td>Old</td><td>5</td><td>13</td><td>0</td><td>11</td><td>0</td><td>1</td><td>0</td><td>62.3</td></tr><tr><td>New</td><td>1</td><td>18</td><td>0</td><td>10</td><td>0</td><td>1</td><td>0</td><td>77.3</td></tr><tr><td rowspan="2">Backhand Return</td><td>Old</td><td>9</td><td>0</td><td>7</td><td>0</td><td>12</td><td>0</td><td>2</td><td>44.7</td></tr><tr><td>New</td><td>3</td><td>0</td><td>18</td><td>0</td><td>7</td><td>0</td><td>2</td><td>73.0</td></tr></table>

| Condition Handle | Miss | Success | Success (%) |
| --- | --- | --- | --- |
| Forehand Corner Old | 6 | 4 | 40.0 |
| New | 4 | 6 | 60.0 |
| In the Middle Old | 8 | 2 | 20.0 |
| New | 6 | 4 | 40.0 |
| Backhand Corner Old | 7 | 3 | 30.0 |
| New | 4 | 6 | 60.0 |

<table><tr><td rowspan="2">Handle</td><td rowspan="2">Win</td><td rowspan="2">Loss</td><td colspan="2">1st round</td><td colspan="2">2nd round</td><td colspan="2">3rd round</td><td colspan="2">4th round</td><td rowspan="2">Total</td></tr><tr><td> $P^4$ </td><td> $T^5(s)$ </td><td>P</td><td>T(s)</td><td>P</td><td>T(s)</td><td>P</td><td>T(s)</td></tr><tr><td>Old</td><td>0</td><td>3</td><td>8</td><td>159</td><td>4</td><td>147</td><td>3</td><td>130</td><td>-3</td><td>-3</td><td>15</td></tr><tr><td>New</td><td>1</td><td>3</td><td>5</td><td>157</td><td>6</td><td>168</td><td>13</td><td>240</td><td>3</td><td>125</td><td>27</td></tr></table>

“Miss” indicates the ball did not land in any scoring zone; zone columns report the number of ball impacts in each zone.

^1WPS is the percentage of the maximum attainable weighted zone score across all trials, with higher values indicating more accurate target placement.

^2FH denotes forehand.

3– indicates the corresponding round was not played/not applicable.

4<sub>P</sub> indicates the score.

5<sub>T</sub> indicates the time.

scientific reports

Scientific Reports

scientific reports

https://doi.org/10.1038/s41598-026-70168-3

Article in Press

$$
o _ {O k} = \frac {s _ {O k}}{f _ {O k}}\tag{2}
$$

$$
\theta_ {k} = \frac {O _ {N k}}{O _ {O k}}\tag{3}
$$

where,

k is the index for the condition (stratum).

$i \in \{ N , O \}$ group indicator: N = new handle, O = old handle.

$s _ { i k }$ number of successes in group i under condition k.

$f _ { i k }$ number of failures in group i under condition k.

$o _ { i k }$ odds of success for group i in condition k.

$\theta _ { k }$ (stratum-specific) odds ratio comparing new vs. old in condition k.

Because performance could differ by condition, the Cochran-Mantel-Haenszel $( \mathrm { C M H } ) ^ { 2 8 }$ approach was applied to pool the condition-specific odds ratios into a single common odds ratio while controlling for condition. Equations 4 and 5 demonstrate this. In plain terms: new vs. old was compared within each condition, and these likefor-like comparisons were combined in a balanced manner so that no single condition dominates. If the $2 \times 2$ table for condition k is

$$
\begin{array}{c c c} & \text {success} & \text {failure} \\ \hline \text {new} (N) & a _ {k} & b _ {k} \\ \text {old} (O) & c _ {k} & d _ {k} \end{array}
$$

then the CMH common odds ratio and stratum totals are

$$
\hat {\theta} _ {\mathrm{MH}} = \frac {\sum_ {k} \frac {a _ {k} d _ {k}}{n _ {k}}}{\sum_ {k} \frac {b _ {k} c _ {k}}{n _ {k}}},\tag{4}
$$

$$
n _ {k} = a _ {k} + b _ {k} + c _ {k} + d _ {k}.\tag{5}
$$

where,

$a _ { k } , b _ { k } , c _ { k } , d _ { k }$ cell counts in condition k as in the table above.

$n _ { k }$ total number of trials/observations in condition k.

$\hat { \theta } _ { \mathrm { M H } }$ Cochran-Mantel-Haenszel (CMH) common odds-ratio estimator across conditions.

$\hat { \theta } _ { \mathrm { M H } }$ is reported accompanied by a 95% confidence interval to indicate the plausible range of improvement.

The CMH estimator assumes independent observations, which does not hold here: every shot came from the same athlete within the same two sessions, so trials are clustered by condition and session and share unmodelled variation such as fatigue, warm-up state and day-to-day form. The effective sample size is therefore smaller than the raw trial count, the nominal interval understates the true uncertainty, and no between-athlete variance can be estimated from a single participant. We therefore report the common odds ratio with its 95% CI and the CMH statistic $\left( \chi ^ { 2 } = 1 5 . 1 0 , \; p \approx 0 . 0 0 0 1 \right)$ as descriptive summaries rather than confirmatory tests; analyses were performed in MATLAB R2025B.

Scientific Reports

Article in Press

https://doi.org/10.1038/s41598-026-70168-3

Fig. 6 Ball impact locations for the accuracy (a–f) and control (g–h) tests. Red: old handle; green: new handle. Zones are labelled A1–A6 (accuracy) and C1–C6 (control); the net lies along the upper edge of each panel.

(a)

(b)

(c)

(d)

(e)

(g)

(f)

(h)

## Results

Performance with the old handle and the newly customized handle was evaluated across three test categories: accuracy, control, and $``  Try-to-Win.$ Results are reported numerically in Table 2a-d and illustrated in Fig. 6a-h. In the figures, red dots indicate impact locations for shots made with the old handle and green dots those made with the new handle.

Table 2a reports serve scores for both handles, and Fig. 6a-h show the corresponding impact locations. Accuracy scores were higher for every serve type with the new handle: the largest difference was for Long FH Nospin to the Middle (86.3% to 97.3%) and the smallest for Long FH Nospin Down the Line (83.3% to 86.7%). The scatter plots are consistent with this pattern, showing impacts that are more tightly clustered within the designated zones, particularly for Long FH Nospin Middle and Long FH Nospin Across Table.

scientific reports

Scientific Reports

https://doi.org/10.1038/s41598-026-70168-3

Article in Press

Table 2b and c summarize control-test outcomes, and Fig. 6g and h show impact locations for the Forehand and Backhand returns. Special-return impact locations are not shown because this test was scored only by success. WPS was higher with the new handle for both Forehand (62.3% to 77.3%) and Backhand returns (44.7% to 73.0%). The scatter plots show more concentrated impacts for the new handle, especially in the Forehand condition. Special returns showed the same pattern, with more successful shots using the new handle; the difference was largest for Backhand returns, where the observed success rate doubled (30.0% to 60.0%).

In the “Try to Win” test, more total points were recorded with the new handle across four rounds (27 vs. 15), with the largest difference in Round 3 (13 vs. 3). Because new handle trials lasted longer (690 s vs. 436 s), points were normalized by time, yielding a slightly higher scoring rate for the new handle (about 0.04 vs. 0.03 points). Given the small sample and round-to-round variability, this difference is suggestive rather than definitive. Nevertheless, the higher total points and time-normalized advantage, together with the recorded win (vs. none with the old handle), are consistent with a practical advantage for the new handle in this athlete’s competitive play, although this test was not a controlled comparison.

Across all testing conditions, the odds of a successful shot were approximately 2.4 times higher with the new handle than with the old handle $\left( \theta _ { M H } \approx 2 . 4 1 \right)$ . To avoid over-interpreting any single drill, a stratified comparison (CMH) was used to evaluate old vs. new within each condition and then combine those comparisons into one overall estimate. Within this athlete, the new handle was associated with higher odds of successful placement; the 95% CI (≈ 1.4−4.1) excludes unity but, given the single-participant fixed-order design, should be read as pre-liminary and associative.

## Discussion

The objective of this study was to develop a systematic design process for creating and manufacturing a customized TT handle to support tetraplegic wheelchair TT players. In the case study, performance was higher with the new handle across all three test categories; given the exploratory single-participant design, this is interpreted as an association observed in this case rather than as confirmation of a causal effect.

This difference was most apparent in the control category, in which the athlete more often returned the ball to the intended zone with the new handle. Although the observed differences were small in a few categories, it should be noted that even small improvements can cumulatively influence the outcome of a set or tournament. Both the coach and the athlete provided positive feedback on the new handle. The coach reported a visible improvement in the athlete’s performance when using the new handle, as reflected in tournament results. Regarding comfort and feel, the athlete noted that the new handle felt better in their hand-especially during longer sessions—since it required no readjustment and did not restrict blood flow. This feedback was gathered informally through ongoing in-person and remote communication with the athlete and coach throughout the year-long development process, rather than via a structured questionnaire, and directly informed iterative design changes. In this case the new handle was associated with more precise placement and, according to the athlete, with less need for mid-rally readjustment. This is consistent with the idea that ergonomically aligned, competition-legal handles may help mitigate functional limitations in tetraplegia.

Several challenges emerged in terms of design and manufacturing. For material selection, balsa was chosen over lightweight PLA, composites and epoxy/foam for good strength to weight characteristics, identical feel to existing wood handles in table tennis bats, general market availability, cheap cost of acquisition, and simpler manufacturing processes, keeping total mass less than 80 g (the athlete’s target); this choice was guided by functional requirements and machinability rather than formal comparative testing, which remains future work. Multiple elastomer candidates (varied Shore hardness) were tested with the athlete; final zones/materials were selected empirically for comfort without dampening feedback. For 4-axis machining, fixturing and toolpaths were tuned to accommodate balsa’s grain and stiffness, minimizing deformation and dust-related issues. Remote collaboration required requirements capture and iteration via annotated images and video; in-person prototyping

Scientific Reports

scientific reports

Article in Press

https://doi.org/10.1038/s41598-026-70168-3

would likely shorten cycles. The digital workflow is generalizable to athletes with similar impairments while remaining tailorable at the individual level.Unlike external aids such as the Active Hands “Angled Aid”, which strap a standard racket to the hand, the present handle integrates retention and control into the bat within the 80 g budget; a quantitative benchmark against such products is future work.

Because hand function and grip vary with injury level (e.g., C4 vs. C6) and presentation, the workflow is intended to be generalisable while each handle stays individually tailored; the geometry derived here is not expected to transfer directly. Validation across presentations is future work.

## Limitations

As a single-athlete, single-coach feasibility evaluation, this study carries several limitations that constrain causal inference and generalization: the findings establish feasibility and individual customization and should not be generalized to tetraplegic athletes broadly. Because the old- and new-handle conditions were tested in a fixed order on separate days, learning, fatigue, recovery, and day-to-day variability cannot be separated from any handle effect, and with only one session per condition, within-athlete variability could not be estimated. The athlete’s warm-up and the within-session test order were not formally standardised, so some session-to-session variation cannot be excluded, particularly for the Try-to-Win test, which was conducted last and included only as a n measure. Both the athlete and coach were aware of which handle was being tested throughout, so expectation effects cannot be ruled out. Furthermore, since all observations come from one athlete under repeated conditions, they are not independent, and the statistical results are therefore descriptive rather than confirmatory; the limited per-condition sample sizes also contribute to the wide 95% confidence interval reported for the pooled odds ratio (1.4 to 4.1).

All classification was performed by a single rater (one of the authors), who was aware of the handle condition throughout, so no inter-rater reliability estimate (for example Cohen’s 𝜅𝜅) is available and rater bias cannot be excluded. Repeated informal review by the same rater gave consistent results, but this indicates only intra-rater consistency. Frame identification relied on manual review of sound and visual cues and was not validated against ground truth, which remains the main source of error once a frame is fixed; for the same reason a continuous distance-based deviation metric was not computed, and zone-based scoring was judged the appropriate resolution for the data collected. The ±1 mm modelling tolerance was likewise not metrologically validated on the final part.

Finally, although the blade and rubber were held constant across conditions, mass distribution, centre of mass, and moment of inertia were not measured, so residual hardware differences between conditions cannot be fully excluded. The ergonomic claims-comfort, reduced readjustment, blood flow, and feel-rest on athlete- and coachreported feedback and design rationale rather than instrumented measurement, and no biomechanical analysis (wrist posture, grip-force distribution, upper-limb kinematics) or structural simulation was performed. The longterm durability of the balsa-polyurethane structure and EPDM zones was not evaluated under realistic usage conditions. Requirements were also captured largely through remote collaboration using annotated images and video, which may introduce miscommunication; in-person prototyping would reduce this risk. Throughout, the protocol was designed to assess this handle for this athlete, not as a general-purpose measurement instrument.

## Future improvements

Several directions follow from this work. The most important is to extend the evaluation beyond a single-participant case study to a multi-athlete series in order to confirm generalizability, and, alongside this, to establish a standardized, para-table-tennis-appropriate test protocol with formal inter-rater procedures. Strengthening the measurement methodology further would involve validating impact locations against ground truth using automated motion tracking, having all recordings scored independently by at least two raters with formal inter-rater reliability (for example Cohen’s 𝜅𝜅) reported, and applying a repeated-measures model once multi-athlete data are available.

scientific reports

Scientific Reports

https://doi.org/10.1038/s41598-026-70168-3

Article in Press

On the evaluation side, the ergonomic and mechanical claims would benefit from objective support, conducting biomechanical analysis (wrist posture, grip-force distribution, upper-limb kinematics), adding instrumented ergonomic measures (interface-pressure mapping, grip-force, and perfusion). Also, performing comparative mechanical and durability/accelerated-wear testing against alternative lightweight materials, guiding soft-touch elastomer selection with instrumented metrics rather than subjective feedback alone, and benchmarking quantitatively against commercial adaptive aids. FEA and vibroacoustic characterization with proper instrumentation also remain as future work.

On the manufacturing side, integrated multi-material additive manufacturing (rigid together with low-Shore TPU) could simplify fabrication and embed soft-touch regions directly, and additive manufacturing more generally warrants investigation as an alternative to CNC-machining balsa, given the potential time savings from eliminating CNC operations. Finally, a custom, glove-like securing mechanism could replace bandaging while preserving feel and compliance.

## Conclusion

This work presented a practical, end-to-end process for designing and manufacturing customized, competition legal TT handles for athletes with tetraplegia. The workflow captures hand geometry, refines the shape on a mesh model, iterates with rapid prototypes, and fabricates the final parts with CNC-machined wood and targeted softtouch zones, translating user needs into a reproducible product that integrates seamlessly with a standard blade. In a case study with a national-team athlete, accuracy and control scores were higher with the new handle across drills, with successful shots showing roughly 2.4× the odds seen with the old handle, a promising association rather than a confirmed, generalizable effect.Importantly, this project could be considered a success as the three original success criteria were met: higher accuracy and placement scores were observed in this case, ergonomics and comfort were improved as evidenced by a reduced need for readjustment and positive user/coach feedback and finally, the reproducibility of the design and manufacturing process was maintained throughout the design flow.

**Acknowledgements** This work was supported by the Finnish Ministry of Education and Culture’s Pilot for Doctoral Programs (Pilot project Mathematics of Sensing, Imaging and Modeling). Special thanks are extended to the manufacturing facilities at the Jamie Hyneman Center (JHC) at LUT University, Lappeenranta, whose resources made the fabrication of this product possible. The authors also thank Scott Semken and Adam Klodowski for their support and guidance during the early stages of the project. Finally, we are grateful to Tero Rantala for coordinating communication between the athletes and the university.

**Author contributions** Sachintha led the development of the design process, conducted the initial prototyping, documented the design iterations, and coordinated overall manuscript editing. Mojtaba developed the testing protocol, supported the design and manufacturing stages, conducted the experiments, and documented the statistical evidence supporting the study claims. Marko planned, executed, and documented the manufacturing process and carried out iterative refinements to achieve the final product. Grzegorz reviewed and revised the manuscript. Aki provided strategic guidance throughout the project and critically reviewed and revised the manuscript.

**Funding** Sachintha Weerasinghe - Finnish Ministry of Education and Culture’s Pilot for Doctoral Programs. This project was also supported by Urheiluopistosäätiö. Mojtaba Mohammadalizadeh, Marko Kasurinen, Grzegorz Orzechowski and Aki Mikkola - Lappeenranta-Lahti University of Technology LUT, Finland.

**Data availability** The datasets generated and/or analyzed during the current study are large and mostly video recordings and therefore not publicly available. The STL file created is specific to the individual in the case study and therefore not provided. They are, however, available from the corresponding author on reasonable request.

Scientific Reports

scientific reports

Article in Press

https://doi.org/10.1038/s41598-026-70168-3

## Declarations

**Ethical approval** An ethical approval was obtained from LUT University, reference is 284/13.02.02/2025. Individual Consent was obtained from all personnel subject to the case study. The complete ethical approval document is available from the corresponding author on reasonable request.

**Consent for publication** All authors have read and approved the final version of the manuscript and consent to its submission and publication. The authors hold ownership of any photographs and graphics included in this article, and do not require external permissions.

**Competing interests** The authors declare no competing interests.

**Open Access** This article is licensed under a Creative Commons Attribution 4.0 International License, which permits use, sharing, adaptation, distribution and reproduction in any medium or format, as long as you give appropriate credit to the original author(s) and the source, provide a link to the Creative Commons licence, and indicate if changes were made. The images or other third party material in this article are included in the article’s Creative Commons licence, unless indicated otherwise in a credit line to the material. If material is not included in the article’s Creative Commons licence and your intended use is not permitted by statutory regulation or exceeds the permitted use, you will need to obtain permission directly from the copyright holder. To view a copy of this licence, visit [http://creativecommons.org/licenses/by/4.0/](http://creativecommons.org/licenses/by/4.0/).

## References

1. Charbonnier, G. et al. Grasping rehabilitation using motor imagery with or without neurofeedback after tetraplegia: a study protocol for a bicentric randomised controlled trial. BMJ Open 14(10), e074652. [https://doi.org/10.1136/bmjopen-2023-074652](https://doi.org/10.1136/bmjopen-2023-074652) (2024).

2. Correia, C. et al. Improving grasp function after spinal cord injury with a soft robotic glove. IEEE Transactions on Neural Systems and Rehabilitation Engineering 28(6), 1407–1415. [https://doi.org/10.1109/TNSRE.2020.2988260](https://doi.org/10.1109/TNSRE.2020.2988260) (2020).

3. Ahn, H., Lee, K. & So, Y. The mediating effect of disability acceptance in individuals with spinal cord injury participating in sport for all. International Journal of Environmental Research and Public Health 18(20), 10883. [https://doi.org/10.3390/ijerph182010883](https://doi.org/10.3390/ijerph182010883) (2021).

4. Tsou, H. K., Chen, H. Y., Shih, K. C., & Lin, Y. C. Para table tennis improves psychological/mental and cardiovascular health in individuals with spinal cord injury. Neurorehabilitation. 1–10, [https://doi.org/10.3233/NRE-240083](https://doi.org/10.3233/NRE-240083) (2024).

5. Kong, P. W. & Man, C. Assessing table tennis technical proficiency in individuals with disabilities: A scoping review. Applied Sciences 14(11), 4815. [https://doi.org/10.3390/app14114815](https://doi.org/10.3390/app14114815) (2024).

6. Van Biesen, D., Mactavish, J., Pattyn, N. & Vanlandewijck, Y. Technical proficiency among table tennis players with and without intellectual disabilities. Human Movement Science 31(6), 1517–1528. [https://doi.org/10.1016/j.humov.2012.07.004](https://doi.org/10.1016/j.humov.2012.07.004) (2012).

7. Guarnieri, A. et al. Notational analysis of wheelchair paralympic table tennis matches. International Journal of Environmental Research and Public Health. 20(5), 3779. [https://doi.org/10.3390/ijerph20053779](https://doi.org/10.3390/ijerph20053779) (2023).

8. Kong, P. W., & Yam, J. W. Shoulder biomechanics of para-table tennis: a case study of a standing class para-athlete with severe leg impairment. BMC Sports Science, Medicine and Rehabilitation. 14(1), [https://doi.org/10.1186/s13102-022-00536-9](https://doi.org/10.1186/s13102-022-00536-9) (2022).

9. International Paralympic Committee. Para table tennis: Classification breakdown, n.d. URL [https://www.paralympic.org/news/para-table-tennis-classi](https://www.paralympic.org/news/para-table-tennis-classification-breakdown)​[f](https://www.paralympic.org/news/para-table-tennis-classification-breakdown)​[i](https://www.paralympic.org/news/para-table-tennis-classification-breakdown)​[cation-breakdown](https://www.paralympic.org/news/para-table-tennis-classification-breakdown). Accessed: 15.11.2025.

10. Slatter, E. R. & Gibb, M. M. A table tennis glove for tetraplegics. Paraplegia 17, 259–261 (1979).

11. Taktak, D. M. An adjustable table tennis bat and grip system for tetraplegics. Spinal Cord 35(1), 61–63. [https://doi.org/10.1038/sj.sc.3100352](https://doi.org/10.1038/sj.sc.3100352) (1997).

12. Lißner, M., Goldberg, T., Townsend, D., Petrinic, N. & Bergmann, J. On the protectiveness of additively manufactured mouthguards. Materials & Design 234, 112371. [https://doi.org/10.1016/j.matdes.2023.112371](https://doi.org/10.1016/j.matdes.2023.112371) (2023).

13. Xhameni, Aferdita, Cheng, Runbei & Farrow, Tristan. A precision method for integrating shock sensors in the lining of sports helmets by additive manufacturing. IEEE Sensors Letters 6(10), 5000704. [https://doi.org/10.1109/LSENS.2022.3205249](https://doi.org/10.1109/LSENS.2022.3205249) (2022).

14. Xie, Jiaqing et al. Study on design and additive manufacturing of customized bionic sports sole for the elderly. IEEE Access 9, 69830–69836. [https://doi.org/10.1109/ACCESS.2021.3078162](https://doi.org/10.1109/ACCESS.2021.3078162) (2021).

15. Meier, M., Tan, K. H., Lim, M. K., & Chung, L. Unlocking innovation in the sport industry through additive manufacturing. Business Process Management Journal. 25(3), 456–475. [https://doi.org/10.1108/BPMJ-10-2017-0285](https://doi.org/10.1108/BPMJ-10-2017-0285) (2019).

scientific reports

Scientific Reports

https://doi.org/10.1038/s41598-026-70168-3

Article in Press

16. Manoharan, V., Chou, S. M., Forrester, S., Chai, G. B., & Kong, P. W. Application of additive manufacturing techniques in sports footwear. Virtual and Physical Prototyping. 8(4), 249–252. 10.1080/17452759.2013.862958 (2013).

17. Strangwood, M. Modeling of Materials for Sports Equipment (Elsevier, 2019). [https://doi.org/10.1016/B978-0-08-102582-6.00001-0](https://doi.org/10.1016/B978-0-08-102582-6.00001-0).

18. Sollapur, S. B., Sharath, P. C. & Waghmare, P. Applications of additive manufacturing in biomedical and sports industry. In Practical Implementations of Additive Manufacturing Technologies (ed. Rajendrachari, S.) 273–290 (Springer, 2024). [https://doi.org/10.1007/978-981-99-5949-5\_13](https://doi.org/10.1007/978-981-99-5949-5_13).

19. Russell, D. A. Acoustics of ping-pong: Vibroacoustic analysis of table tennis rackets and balls. Journal of Sports Sciences 36(23), 2644–2652. [https://doi.org/10.1080/02640414.2018.1462578](https://doi.org/10.1080/02640414.2018.1462578) (2018).

20. International Table Tennis Federation. Ittf statutes 2025 (effective 1 january 2025), 2025. URL [https://documents.ittf.sport/document/353](https://documents.ittf.sport/document/353). Fifty-third edition. Lausanne, Switzerland: ITTF.

21. Forest Products Laboratory, USDA. Wood Handbook: Wood as an Engineering Material. U.S. Department of Agriculture, Forest Service, Forest Products Laboratory, Madison, WI, USA, 2010. URL [https://www.fpl.fs.usda.gov/documnts/fplgtr/fpl\_gtr190.pdf](https://www.fpl.fs.usda.gov/documnts/fplgtr/fpl_gtr190.pdf). General Technical Report FPL-GTR-190.

22. European Committee for Standardization. EN 204:2016 – Classification of thermoplastic wood adhesives for non-structural applications (D1–D4), 2016. URL [https://standards.iteh.ai/catalog/standards/cen/8724b05e-6c73-4966-8143-c8ca5e09fa20/en-204-2016](https://standards.iteh.ai/catalog/standards/cen/8724b05e-6c73-4966-8143-c8ca5e09fa20/en-204-2016). European Standard, CEN.

23. Evans, P. D., Haase, J. G. & Kiguchi, M. The search for durable exterior clear coatings for wood. Coatings 5(4), 830–864. [https://doi.org/10.3390/coatings5040830](https://doi.org/10.3390/coatings5040830) (2015).

24. Costa, N. L. et al. A review of epdm (ethylene propylene diene monomer) rubber-based nanocomposites: Properties and progress. Polymers. 16(12), 1720. [https://doi.org/10.3390/polym16121720](https://doi.org/10.3390/polym16121720) (2024).

25. ASTM International. Astm d2240-15: Standard test method for rubber property—durometer hardness. [https://store.astm.org/d2240-15.html](https://store.astm.org/d2240-15.html), (2015).

26. International Table Tennis Federation. Ittf statutes 2026 (effective 1 january 2026), 2026. URL [https://www.ittf.com/statutes/](https://www.ittf.com/statutes/). Article 2.9.1.5, p. 42. Lausanne, Switzerland: ITTF.

27. Tam’as Rudas. Odds Ratios in the Analysis of Contingency Tables. Number 07-119 in Quantitative Applications in the Social Sciences. SAGE Publications, Thousand Oaks, CA; London, 1998. ISBN 9780761903628.

28. Hermans, L. et al. Optimal weighted estimation versus cochran-mantel-haenszel. Communications in Statistics - Simulation and Computation 51(7), 3645–3659. [https://doi.org/10.1080/03610918.2020.1720735](https://doi.org/10.1080/03610918.2020.1720735) (2022).

**Publisher's note** Springer Nature remains neutral with regard to jurisdictional claims in published maps and institutional affiliations.

## Authors and Affiliations

**Sachintha Alwis Weerasinghe**<strong>^1</strong>  **· Mojtaba Mohammadalizadeh**<strong>^1</strong>  **· Marko Kasurinen**<strong>^2</strong>  **· Grzegorz Orzechowski**<strong>^3</strong>  **· Aki Mikkola**<strong>^1</strong>

Sachintha Alwis Weerasinghe [sachintha.alwis.weerasinghe@lut.fi](mailto:sachintha.alwis.weerasinghe@lut.fi)

Department of Mechanical Engineering, LUT University, Yliopistonkatu 34, 53850 Lappeenranta, Finland

2 University Services, LUT University, Yliopistonkatu 34, 53850 Lappeenranta, Finland

3 Department of Mechanical Engineering, LUT University, Mukkulankatu 19, 15210 Lahti, Finland

Scientific Reports

scientific reports
