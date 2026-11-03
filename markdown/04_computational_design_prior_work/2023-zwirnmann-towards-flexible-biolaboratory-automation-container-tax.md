---
id: 2023-zwirnmann-towards-flexible-biolaboratory-automation-container-tax
title: "Towards Flexible Biolaboratory Automation: Container Taxonomy-Based, 3D-Printed Gripper Fingers"
category: computational_design_prior_work
year: "2023"
authors: "Henning Zwirnmann; Dennis Knobbe; Utku Culha; Sami Haddadin"
doi: "10.1109/iros55552.2023.10342218"
url: "https://arxiv.org/abs/2302.03644"
status: saved
source_type: ocr
source_file: "../../corpus/04_computational_design_prior_work/ocr/2023-zwirnmann-towards-flexible-biolaboratory-automation-container-tax.md"
mit_link: "https://libproxy.mit.edu/login?url=https://doi.org/10.1109/iros55552.2023.10342218"
topics: [gripping, tube, additive-manufacturing, opening, screw-cap-closure, refill-reuse, bottle, dispensing, friction-texture, reclosing, limb-difference, stroke-hemiplegia, twisting, flip-top-hinge, weight-mass]
cites: []
cited_by: []
related: [2017-wolniakowski-task-and-context-sensitive-gripper-design-learning, 2024-kremer-constrained-trajectory-optimization-and-force-control-for, 2023-park-portable-3d-printed-hand-orthosis-with-spatial-stiffness, 2021-liu-synthesizing-diverse-and-physically-stable-grasps-with, 2024-shao-bimanual-grasp-synthesis-for-dexterous-robot-hands, 2019-yoo-development-of-3d-printed-myoelectric-hand-orthosis-for, 2026-weerasinghe-systematic-process-for-design-and-manufacturing-of, 2025-saglam-design-and-evaluation-of-a-hand-anatomy-based-3d-printed]
---
# Towards Flexible Biolaboratory Automation: Container Taxonomy-Based, 3D-Printed Gripper Fingers

arXiv:2302.03644v2 [cs.RO] 15 Dec 2023

2023 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS) [Accepted Version] October 1-5, 2023. Detroit, USA

# Towards Flexible Biolaboratory Automation: Container Taxonomy-Based, 3D-Printed Gripper Fingers\*

Henning Zwirnmann, Dennis Knobbe, Utku Culha and Sami Haddadin

**Abstract— Automation in the life science research laboratory is a paradigm that has gained increasing relevance in recent years. Current robotic solutions often have a limited scope, which reduces their acceptance and prevents the realization of complex workflows. The transport and manipulation of laboratory supplies with a robot is a particular case where this limitation manifests. In this paper, we deduce a taxonomy of biolaboratory liquid containers that clarifies the need for a flexible grasping solution. Using the taxonomy as a guideline, we design fingers for a parallel robotic gripper which are developed with a monolithic dual-extrusion 3D print that integrates rigid and soft materials to optimize gripping properties. We design fine-tuned fingertips that provide stable grasps of the containers in question. A simple actuation system and a low weight are maintained by adopting a passive compliant mechanism. The ability to resist chemicals and high temperatures and the integration with a tool exchange system render the fingers usable for daily laboratory use and complex workflows. We present the task suitability of the fingers in experiments that show the wide range of vessels that can be handled as well as their tolerance against displacements and their grasp stability.**

## I. INTRODUCTION

Not least due to the COVID-19 pandemic, research in biological laboratories (biolabs) has recently gained scale and medial attention [1]. The use of robots that take over tasks in this endeavor has increased in recent years [2], thus making it more reproducible, efficient, and safe [3]. However, in particular in smaller labs, researchers often do not deploy robotic laboratory helpers due to their high costs and their low flexibility with respect to handling labware of different vendors and ever-changing laboratory protocols [3]. If a team uses a robot despite these obstacles, the most common devices are liquid handling machines [4]. However, the generic and efficient robotic execution of the preceding and subsequent steps, i.e., handling liquid containers and transporting them between different stations in the laboratory, is often neglected.

A typical process that involves handling many different containers is PCR preparation [5]: A sample is cultured in either a flask or a Petri dish, from which it is transferred

to a microcentrifuge tube to extract its DNA. To this end, specific reagents are added that are stored in cryogenic tubes. The DNA is then pipetted into a 96-well plate and supplemented with ultrapure water, often kept in bottles of 1 L. The variety of containers in this common process shows that using a separate gripping tool for each vessel is inefficient. Instead, relying on one gripper to handle all containers is advantageous, as is the natural case for a human.

Many systems for robotic biolaboratory automation employ 1-degree-of-freedom grippers. The relevant containers for simple workflows can be handled with a pinch grasp while maintaining a plain control mechanism. Liquid handling workstations, e.g., Beckman Coulter Biomek Cell Workstation [6], often come with parallel grippers that can reliably move rectangular containers such as 96-well plates inside the device. This design limits the range of equipment that can be handled to the necessary minimum. The same applies to the Mobile Robotic Chemist [7], for which the authors use a parallel gripper with fine-tuned fingers to handle the labware in their experiment. Fleischer et al. describe a dual-arm robot performing different laboratory transport and manipulation tasks [8]. They equip a parallel gripper with different fingers that depend on the main tasks of the arms. Although this approach allows for more flexibility, the range of tools is limited to two finger pairs simultaneously, and it requiring the availability of two robotic arms.

To increase the versatility of a gripper while maintaining a simple control mechanism, researchers have developed various methods [9]. Underactuation is a principle that enables a robotic system to have more degrees of freedom than actuators [10]. Birglen has presented underactuated fingers called “PaCoMe” (Passive Cord Mechanism) for a 1-degree-of-freedom parallel gripper that can grasp a variety of objects using pinch and power grasps [11]. Designed

Fig. 1. Fingers developed holding a Petri Dish.

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">\*We gratefully acknowledge the funding of this work by the Alfried Krupp von Bohlen and Halbach Foundation. We gratefully acknowledge the funding of this work by the Deutsche Forschungsgemeinschaft through the Gottfried Wilhelm Leibniz Programme (award to Sami Haddadin; grant no. HA7372/3-1).</span></small>

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">Henning Zwirnmann, Dennis Knobbe and Sami Haddadin are with the Chair of Robotics and Systems Intelligence, School of Computation, Information and Technology, Technical University of Munich. All authors are with the Munich Institute of Robotics and Machine Intelligence, Technical University of Munich, 80797 Munich, Germany. [henning.zwirnmann@tum.de](mailto:henning.zwirnmann@tum.de)</span></small>

© 2023 IEEE. Personal use of this material is permitted. Permission from IEEE must be obtained for all other uses, in any current or future media, including reprinting/republishing this material for advertising or promotional purposes, creating new collective works, for resale or redistribution to servers or lists, or reuse of any copyrighted component of this work in other works. DOI: [10.1109/IROS55552.2023.10342218](https://doi.org/10.1109/IROS55552.2023.10342218)

1

for industrial applications, these fingers are unsuitable for handling specific biolab labware. Anthropomorphic hands are a versatile class of end-effectors often based on underactuation (e.g., [12]); however, they still come with a higher number of actuators. The electromechanical control methods they require introduce another layer of complexity, thus rendering them impractical for biolab applications at their current developmental state.

Soft robotics fundamentally relies on underactuation: viscoelastic materials allow the continuum deformation of mechanical structures and generate virtually infinite degrees of freedom, enabling soft grippers to grasp various items [13]. One example is the utilization of the Fin Ray Effect, which is grounded on the physiology of fish fins, to maximize the contact area and thus contact forces [14]. Tendon-driven approaches are another variant that combine both rigid and soft materials and can therefore achieve pinch and power grasps [15]. However, a drawback of these solutions is their inability to sense force feedback from the environment [16], which is a requirement in force-sensitive and highly precise manipulation tasks in a biolab.

Commercial grippers, such as the BarrettHand^1(Barrett Technology, USA) or the Robotiq 2F^2(Robotiq, Canada), can manipulate a wide range of objects. However, their elaborate electromechanical control methods would introduce another layer of complexity into the laboratory. Consequently, researchers who want to employ these tools for complex workflows such as the PCR example described above, spend more time maintaining or extending the gripper.

To address the shortcomings of the solutions presented, we developed fingers that allow flexibility for grasping while keeping a simple integrability with a robotic system. We initially deduced a taxonomy of containers used in a biolaboratory to define ”flexibility“ in this context. Containers are separated by weight, size, and opening, thus leading to principal requirements that a gripper must satisfy. Our contributions are in detail:

• specification of a taxonomy of liquid containers used in a life science laboratory to deduce gripper requirements,

• identification and adjustment of suitable finger design to make it biolab-compatible,

• development of suitable fingertips based on the objects to be grasped,

• presentation of finger applicability in biolab tasks, including integration with a finger exchange system.

The remainder of the paper is organized as follows: In Section II, we analyze the requirements that a suitable gripper must satisfy. Section III deals with the design based on these requirements and the fabrication of the gripper fingers using a 3D printer. Their usability is validated in Section IV by presenting the results of several qualitative and quantitative experiments and benchmarking them against another finger pair. Finally, we summarize our findings and provide an outlook in Section V.

## II. REQUIREMENT ANALYSIS

## A. Taxonomy of Biolaboratory Containers

To define a gripper’s requirements, we initially compiled a list of liquid containers regularly used in a biolab. We categorized them in a hierarchy based on their graspingrelated properties (cf. Fig. 2): We first separated them based on their weight, thus differentiating between lightweight items that can be precisely placed using a pinch grasp (up to 300 g with liquid), and heavy equipment transported using a power grasp (up to 1500 g with liquid). The latter category consists of bottles that are heavy due to the weight of their material and the amount of liquid contained. For pinch grasps, we differentiated further by the width and diameter, respectively, of the items in question: Different types of tubes are the thinnest containers that are handled. Petri dishes, in particular, belong to medium-sized vessels. Cell culture flasks and well plates with widths greater than 8 cm are the widest items that must be handled. For further manipulation, we eventually differentiated by the closing mechanism of a vessel: Cryo- and centrifuge tubes, cell culture flasks, and many heavy bottles are closed with a screw cap. Microcentrifuge or PCR tubes and other bottles come with a snap cap. Petri dishes have a loose lid on top, whereas well plates are either open or eventually sealed with foil. The last row shows exemplary containers, as depicted in Fig. 3.

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">^1[https://advanced.barrett.com/barretthand](https://advanced.barrett.com/barretthand), last accessed 13 February 2023 ^2[https://robotiq.com/products/2f85-140-adaptive-robot-gripper](https://robotiq.com/products/2f85-140-adaptive-robot-gripper), last accessed 13 February 2023</span></small>

Fig. 2. Requirement-based taxonomy of biolab liquid containers (see Fig. 3 for each corresponding container type). Opening and closing lids with grey background can be done using other devices.

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">© 2023 IEEE. Personal use of this material is permitted. Permission from IEEE must be obtained for all other uses, in any current or future media, 2 including reprinting/republishing this material for advertising or promotional purposes, creating new collective works, for resale or redistribution to servers or lists, or reuse of any copyrighted component of this work in other works. DOI: [10.1109/IROS55552.2023.10342218](https://doi.org/10.1109/IROS55552.2023.10342218)</span></small>

Fig. 3. Variety of biolab liquid containers with numbers according to the taxonomy in Fig. 2.

TABLE I. Grasp types (see Fig. 9) per container (see Fig. 2)

| Container ↓ / Grasp → | Top | Side Insertion Power |
| --- | --- | --- |
| 1 \| Microcentrifuge tubes | ✓ | ✓ |
| 2 \| Cryotubes | ✓ | ✓ |
| 3 \| Centrifuge tubes | ✓ | ✓ |
| 4 \| Petri dishes |  | ✓ |
| 5 \| Cell culture flasks | ✓ | ✓ |
| 6 \| Well plates | ✓ | ✓ |
| 7 \| Disinfectant |  | ✓ |
| 8 \| Glass bottles |  | ✓ |

We note here that this taxonomy might not be comprehensive because individual biolab tasks could require different containers or variants of those described here. This rule applies especially to the wide variety of commercially bottled liquids, where we consider the disinfectant as one example. However, particularly for the pinch grasp scenario, our taxonomy shows the vessels that are used for the most relevant biolab tasks (see e.g., [17] for cell culture, or overviews provided by plasticware suppliers^3) or variants of the latter, e.g., PCR tubes that are miniature versions of microcentrifuge tubes with smaller volumes (0.1 mL instead of 1.5 mL). In addition, some containers come in standardized dimensions (see e.g. [18], [19] for 96-well plates).

Different grasp types have to be applied depending on the equipment used with a container, which is similar to the manufacturing grasp taxonomy presented by Cutkosky [20]. We show a mapping of containers and grasps in Table I and exemplary situations in Fig. 9.

## B. Robotic Arm and Tool Exchange System

We use a Franka Emika Research (Franka Emika GmbH, Germany) robotic arm in our experiments [21], equipped with the Franka Emika $\mathrm { H a n d ^ { 4 } }$ , a two-finger parallel gripper with one actuator. As the travel width of the gripper jaws is 83 mm, an additional set of requirements results from the robotic system. We employ a tool exchange system described in [22] to enable the robot to exchange fingers autonomously.

## C. Requirement Derivation

We can deduce the minimum requirements on a biolab gripper based on the container taxonomy in Section II-A: We require that a gripper can grasp a standard 96-well plate with a top width of 83 mm [18], [19] (requirement R1a).

At the other end of the scale, it must perform stable grasps of thin containers, such as microcentrifuge and cryotubes that measure down to 6 mm in diameter (requirement R1b). Of the four closing mechanisms listed, the gripper is only required to handle the loose, overhanging lid. Devices to open screw caps are readily available on the market because of their omnipresence [23]. The same applies to sealing 96-well plates, which has very different requirements that special sealing devices can meet. Snap caps can be found in different varieties (see Fig. 3), and fixtures in the laboratory can be used to open them. However, handling containers with loose and overhanging lids requires our gripper to be designed in such a way that it can grasp them below the overhang. We call this requirement ”tip suitability“, as it is used for side grasps with the tip, in particular for Petri dishes (cf. Table I) (requirement R2). The third requirement derived from the taxonomy is that the gripper can carry containers up to 1500 g (requirement R3).

The robotic system with which the gripper is used imposes further requirements on its design: As described in Section I, it is standard in laboratory automation today to use robots with a 1-degree-of-freedom parallel gripper, which we adopt here. For a robotic system to act as a productive and versatile helper in the biolab, it must be able to use different tools in one workflow, e.g., by handling a pipette as presented in [24] after provisioning a container. If a gripper cannot handle these tools itself, it is, therefore, another requirement that its fingers can be changed autonomously using a tool exchange system. Likewise, complex robotic workflows often necessitate integrating force feedback from the environment into task execution. Hence, we require good force transmission and a lightweight gripper design. We summarize these requirements as ”Robotic Suitability“ (requirement R4).

As a last requirement, we demand that the gripper withstand heat and treatment with chemicals (requirement R5) because biolab equipment is often in direct contact with biologically active materials, e.g., cells, and can thus be contaminated. For sterilization, labware is inserted into an autoclave that creates pressurized steam at $1 2 1   ^ { \circ } \mathrm { C } .$ Therefore, to be reusable, a gripper must be able to withstand this treatment for 30 min to 60 min [17], as well as disinfection using ethanol or isopropyl alcohol.

## D. Requirement Fulfillment of the State of the Art

We conclude the requirements analysis by matching the state of the art described in Section I with them. The results are summarized in Table II and show that no single solution satisfies all requirements R1-R5.

All of the grippers considered satisfy requirement R1, i.e. their strokes exceed our required range. This includes Burger’s fine-tuned yet simple fingers [7] if they are mounted to the Franka Hand gripper that we consider. We do not assume, however, that they can carry the maximum payload that we demand (R3) due to their low contact area. Birglen’s underactuated fingers [11] and the Robotiq $2 \mathrm { F } ^ { 2 }$ have planar fingertip interfaces; therefore, they cannot handle containers with overhanging lids (R2). If they grasp a Petri dish, they

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">3<sub>e</sub>.g., [https://thermofisher.com/de/de/home/life-science/lab-plasticware-supplies.html](https://thermofisher.com/de/de/home/life-science/lab-plasticware-supplies.html), last accessed 13 February 2023</span></small>

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">^4[https://franka.de/ecosystem/](https://franka.de/ecosystem/), last accessed 28 February 2023</span></small>

© 2023 IEEE. Personal use of this material is permitted. Permission from IEEE must be obtained for all other uses, in any current or future media, including reprinting/republishing this material for advertising or promotional purposes, creating new collective works, for resale or redistribution to servers or lists, or reuse of any copyrighted component of this work in other works. DOI: [10.1109/IROS55552.2023.10342218](https://doi.org/10.1109/IROS55552.2023.10342218)

3

TABLE II. Requirement fulfillment of the state of the art: Birglen [11], Burger [7], Robotiq $2 \mathrm { F } ^ { 2 }$

| Requirement | Birglen Burger | Robotiq |
| --- | --- | --- |
| R1: Stroke exceeds [5mm;83mm] | ✓ ✓ | ✓ |
| R2: Tip suitability | ✓ |  |
| R3: Maximum payload ≥ 1.5kg | ✓ | ✓ |
| R4: Robotic suitability | ✓ ✓ |  |
| R5: Temperature and chemical resistant | ✓ | ✓ |

would only lift the lid, but they cannot transport it with the vessel containing the liquid. The Robotiq gripper also lacks the robotic suitability (R4) that we demand, meaning that it cannot be used with a tool exchange system and it cannot handle pipettes or other tools. Finally, Birglen’s fingers are 3D-printed with an undisclosed material ”with properties very similar to $\mathrm { A B S ^ { \omega } }$ [11]. The latter starts deforming at a temperature of about $1 0 0   ^ { \circ } \mathrm { C } ^ { 5 }$ and hence does not meet requirement R5. While the grip tape applied is not described in more detail, one can suppose that it is also not stable under these conditions.

## III. FINGER DESIGN AND FABRICATION

## A. Basic Design Considerations

Comparing the minimum and maximum required opening widths (5 mm and 83 mm, respectively; requirement R1 according to Table II) and the travel width of the gripper of 83 mm leads to restrictions on the position of the fingertips: They must be parallel and exactly touch each other when the gripper is closed. A narrow container could not be grasped with sufficient force if they were separated. If, conversely, the fingertips were overlapping too much, they would not be able to grasp a wide container. This circumstance is illustrated in Fig. 4 and prevents the use of e.g., the standard fingers that come with the Franka Hand^4. We note here that many items are stored in racks; hence, they must be gripped with the tip of the fingertip when grasped from the top, as shown in Fig. 9a. This prevents a design where the fingertip has a wide opening at the tip, followed by a step after which it gets narrow. The need to keep the gripper’s design, fabrication, and control simple also prohibits using a gearbox that would allow for a larger transmission between the travel width of the jaws and the opening width at the tip.

These considerations only define the position of the fingertips with respect to the base but not the design of the fingers. The necessity to engineer this part, too, arises from the maximum transport payload (requirement R3). A simple planar face as suggested by Fig. 5a results in a small contact area and low grasp stability, thus contradicting R3. A bent design improves the grasping properties (see Fig. 5b). However, this rigid design is not ideal for adapting to different shapes of the bottles to be expected. A flexible material, as presented in Section I and shown in Fig. 5d, excels in these tasks. Still, it has limitations in sensing feedback from the environment, as discussed in Section I. A suitable compromise is a semi-flexible design consisting of several rigid links connected

Fig. 4. Pinch grasp: d, $d _ { { m i n } } , \; d _ { { m a x } } ,$ and $d _ { r e q }$ are the displayed, minimum, maximum, and required opening widths of the gripper at the tip. Only fingertips parallel to the edge of the base allow grasping all objects (green checkmarks), while the overlapping and separated configurations do not (red crosses).

Fig. 5. Power grasp: The more to the right, the higher the grasp stability due to the bigger contact area of the finger. Shown designs: (a) Rigid, (b) rigid and bent, (c) rigid links connected with joints, (d) flexible material.

with joints, thus allowing a finger to adjust better to the object’s shape (see Fig. 5c).

## B. Passive Compliant Mechanism

We based our design on a passive compliant mechanism to achieve flexibility for pinch, and power grasps using a parallel gripper with one actuator at the base. As described in Section III-A, this choice allows high stability for power grasps while maintaining the ability to perform precision grasps with the tip. Birglen’s underactuated ”PaCoMe“- fingers [11] meet these requirements, using three springs as passive elements to increase the degrees of freedom. We decided to adopt this design. However, as it fails to meet two of the five requirements that we posit, we need to introduce key modifications to make it useable in a biolab context.

## C. Choice of Soft Material

We decided to fabricate the fingers as a monolithic dualextrusion 3D print to pursue a rapid-prototyping approach and generate reproducible results. This allowed us to use a soft printing material for the tip and the two inside links, as shown in Fig. 8, to enhance the grasping capabilities of the fingers. This feature mimics the properties of soft human skin. By this means, the fingers adapt better to the shape of an object, dampen shocks at the moment of grasping, and the friction between the fingers and containers is increased. Form

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">^5[https://3dinsider.com/melting-point-abs/](https://3dinsider.com/melting-point-abs/), last accessed 1 March 2023</span></small>

© 2023 IEEE. Personal use of this material is permitted. Permission from IEEE must be obtained for all other uses, in any current or future media, including reprinting/republishing this material for advertising or promotional purposes, creating new collective works, for resale or redistribution to servers or lists, or reuse of any copyrighted component of this work in other works. DOI: [10.1109/IROS55552.2023.10342218](https://doi.org/10.1109/IROS55552.2023.10342218)

4

closure also guarantees the stability of the dual-material print. We discarded depending on grip tape, an often used simple and cheap option, such as seemingly for Birglen’s fingers [11]. On the one hand, it does not adapt to the finegrained design of our fingertip (cf. Section. III-D). On the other hand, it is typically not resistant to constant exposure to high temperatures and alcohol, i.e., it does not conform to requirement R5.

Instead, we used FilaFlex Ultrasoft (Recreus Industries, S.L., Spain) for the second extruder to coat the finger elements with a soft material. This thermoplastic polyurethane (TPU) has Shore hardness A $7 0 . ^ { 6 }$ It is resistant to heat and chemicals in comparison to other common 3D-printable materials, e.g. NinjaTek Cheetah (Fenner Drives, Inc., USA). We also tried FilaFlex Pro (Shore hardness A 60; Recreus Industries, S.L., Spain), which is the softest filament available for a fused deposition modeling (FDM) printer like the one used by us (see Section III-G for the printing process). We eventually decided against it because of its lower resistance to wear and tear experienced in our experiments. We also tested the slightly less flexible Arnitel ID 2045 (Shore hardness D 34; DSM, The Netherlands). While this material is well printable, its friction coefficient and shape adaptability lag behind FilaFlex Ultrasoft.

As an alternative to dual-extrusion printing, we designed a mold into which a finger made of plain PLA is inserted, and that is then filled with silicone (Mold Star 15 SLOW and Ecoflex 00-30, Smooth-On, Inc., USA; Shore hardness A 15 and 00-30, respectively) to create a sleeve around the tip. We found this unfavorable due to too high friction and low durability of these materials. Because of this and the time-consuming fabrication, we eventually chose the dualextrusion printing approach.

## D. Fingertip Design

A sketch of the fingertip surface printed with the soft material described in Section III-C is shown in Fig. 6. To accommodate the multitude of shapes in the pinch scenario (cf. the taxonomy in Fig. 2), we designed it with several cutouts. This feature enables the simultaneous grasp of a Petri dish and its lid, which is often wider than the container itself and lies loosely on top. It also provides stable grasps of other round containers, e.g., centrifuge tubes, which must be gripped firmly to decap them. Additionally, we slightly rounded the first millimeters of the tip so containers are “guided” into the opening. This feature is crucial because, according to the manufacturer, the maximum opening width of the gripper is 83 mm, i.e., equal to the width of a 96- well plate. Including the fillet increased the tolerance against displacements while picking up wide objects.

## E. Joint Design and Spring Considerations

The joints connecting two links, as shown in Fig. 7a, are another feature of the monolithic print. To still allow them to rotate, the optimal gap distance between the inner and

(2)

(3)

(4)

(5)

Fig. 6. Fingertip features: (1): Cutout for tubes (side grasp), (2) rounded tip, (3) cutout for microcentrifuge tubes (top grasp), (4) cutouts for Petri dishes and centrifuge tubes and (5) overhang to grasp Petri dishes.

(a) Joint with (1) rectangular stopper and (2) optimized gap between inner and outer part.

(b) Finger holder with (1) latch bolt, (2) loosening hooks and (3) holder bars.

Fig. 7. 3D-printed features of the finger system

outer parts was determined. While a smaller gap leads to better finger stability and to less wobbly behavior, a toosmall space makes both parts stick together and renders the print unusable. We found 0.3 mm to be the distance that optimizes these constraints with our print settings (0.2 mm layer height, 0.4 mm line width). To prevent overstretching in the wrong direction, we also added rectangular stoppers to the appropriate sides of the joints.

We chose the springs according to the theoretical derivation in [11], i.e., a stiff spring close to the base (spring constant D<sub>i</sub>, see Fig. 8) and two softer springs for the other two locations (spring constant D<sub>o</sub>). Unlike the author, we placed the spring near the base inside to use tension springs here, while outside we would have needed to insert compression springs. As is visible in Fig. 9, the placement inside does not limit the range of containers grasped.

## F. Final Design

We provide a drawing of a finger in Fig. 8 and an overview of the measurements and other characteristics in Table III. We experimented with different lengths of the links and the base and concluded that dimensions similar to the ones presented in [11] are favorable. On the one hand, this allows grasping all containers presented in the taxonomy (Fig. 2), particularly the wide bottles. On the other hand, even when the jaws are fully opened, the fingers only exceed the width of the Franka Hand gripper (visible in Fig. 1 in the top left corner) by 1 cm, i.e., we did not encounter limitations due to their size. Besides, adopting similar lengths as in [11] allows to transfer conclusions regarding the grasp stability analysis performed in that publication.

We believe that the fingers described in this study are scalable, e.g., their miniaturization can be a desirable feature

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">^6[https://smooth-on.com/pw/site/assets/files/30090/durometerchart.png](https://smooth-on.com/pw/site/assets/files/30090/durometerchart.png) for a hardness scale, last accessed 1 March 2023</span></small>

© 2023 IEEE. Personal use of this material is permitted. Permission from IEEE must be obtained for all other uses, in any current or future media, including reprinting/republishing this material for advertising or promotional purposes, creating new collective works, for resale or redistribution to servers or lists, or reuse of any copyrighted component of this work in other works. DOI: [10.1109/IROS55552.2023.10342218](https://doi.org/10.1109/IROS55552.2023.10342218)

5

Fig. 8. Drawing of a right finger. Grey: Printed with PLA. Blue: Printed with TPU.

TABLE III. Finger characteristics

| Feature | Size |
| --- | --- |
| Length of inside links l<sub>i</sub> | 3.54cm |
| Length of outside links l<sub>o</sub> | 3.20cm |
| Joint length lj | 0.96cm |
| Protrusion length l<sub>p</sub> | 1.52cm |
| Tip length l<sub>t</sub> | 5.09cm |
| Finger length from base to tip l<sub>tot</sub> | 15.05cm |
| Finger height h | 2.10cm |
| Link width w<sub>l</sub> | 1.00cm |
| Base length l<sub>b</sub> | 6.45cm |
| Soft material layer width at tip inside | 0.15cm |
| Soft material layer width around links | 0.02cm |
| Spring constant outside springs D<sub>o</sub> | 13.80Ncm^-1 |
| Spring constant of inside spring D<sub>i</sub> | 44.97Ncm^-1 |
| Weight (after print) | 48g |
| Weight (with springs and latch bolt) | 99g |
| Price per print (without springs and latch bolt) | ≈ 3 e |

for future developments, particularly in combination with a different gripper. However, a design study to optimize the sizes of all characteristics would exceed the scope of this publication.

## G. 3D Print, Postprocessing and Tool Exchange

We developed our fingers in SolidWorks 2020 (Dassault Systemes, France), sliced in Cura 5.2 (Ultimaker, \` The Netherlands), and finally printed with an Ultimaker 3 Extended dual extrusion filament printer. We identified CHRONOS PLAtech (OLYMPfila, Germany) as the suitable primary material because it can resist temperatures of up to $1 2 5   ^ { \circ } \mathrm { C }$ after post-tempering, as well as treatment with alcohol, thus meeting requirement R5.

The fabrication in one print limits the necessary post-processing to a minimum: The joints are loosened in case the parts stick slightly together, and lubricant is added. The grasping surfaces are also coated with three layers of rubber spray (mibenco GmbH, Germany) to increase friction further. According to the manufacturer, this spray is resistant to the required temperature and alcohol. Eventually, the springs and the latch bolt to mount the fingers to the gripper are attached.

Fig. 7b shows the finger holder designed for the finger in combination with the tool exchange system described in [22]. It is mounted fixed and keeps a finger while not in use. The robot moves the jaw against the latch bolt (1) to pick

(a) Microcentrifuge tube top grasp

(b) Duran bottle power grasp

(c) Cell culture flask side grasp

(d) 96-well plate insertion grasp

Fig. 9. Grasping scenarios

up a finger. With sufficient force, the bolt slips into place, and a spring in the jaw secures it. To place the finger down again, the jaw is first moved against the two hooks on the right (2) that loosen the spring and release the finger. The latter is then placed again between the two bars (3).

## IV. EXPERIMENTAL RESULTS

## A. Static Grasping Capabilities

Various static grasping scenarios are shown in Figs. 1 and 9. We note that all relevant containers from the taxonomy can be grasped and lifted with the grasp type combinations defined in Table I. For some containers, particularly for tubes where some processes require the subsequent handling of several objects, we additionally designed 3D-printed storage racks with suitable distances between the individual containers that allow clean grasps.

## B. Container Displacement Tolerance

To test the tolerance of our fingers with respect to small displacements of a container during grasping, we measured the maximum distance that the latter may have from an ideal position while still ensuring a stable grasp. This happened along all three dimensions for the various grasp types shown in Fig. 9. We use the end-effector frame to describe the directions, i.e., z points along the longest finger side, y along the base and the sliding direction of the jaws, and x along the finger height (cf. Fig 8).

We manually placed the container at a fixed position on grid paper with 1 mm spacing to measure the tolerance. For each axis, we positioned the end-effector in an optimal position above the object and instructed it to be shifted a certain distance before grasping. This happened using the robot control software Desk (Franka Emika GmbH,

© 2023 IEEE. Personal use of this material is permitted. Permission from IEEE must be obtained for all other uses, in any current or future media, including reprinting/republishing this material for advertising or promotional purposes, creating new collective works, for resale or redistribution to servers or lists, or reuse of any copyrighted component of this work in other works. DOI: [10.1109/IROS55552.2023.10342218](https://doi.org/10.1109/IROS55552.2023.10342218)

6

Fig. 10. Maximum displacement tolerance measurements. See Fig. 3 for containers and Fig. 9 for grasp types. Directions conform to end-effector frame (see Fig. 8). Values for items with \* depend on storage rack dimensions and spacings. Error bars denote the positioning accuracy of 2 mm on grid paper.

Fig. 11. Grasp robustness measurements for our fingers and benchmark. See Fig. 3 for containers and Fig. 9 for grasp types. Directions conform to end-effector frame (see Fig. 8). The benchmark cannot grasp the Petri dish, hence it is not shown. Error bars display the standard deviation from five measurements.

Germany) that allows 1 mm accuracy. The resulting distance is the sum of the maximum displacements in positive and negative direction that still facilitate a stable grasp. Reporting this way also accounts for asymmetric objects. The accuracy thus achieved and shown in the plot is, therefore, 2 mm.

The results are shown in Fig. 10a. We chose containers from all groups as presented in Fig. 2 except the cryotubes, which have roughly the same dimensions as microcentrifuge tubes. Values bigger than 40 mm are denoted as ”> 40“, implying that the configuration in question is very stable with respect to displacements. We see that the tolerance in y-direction is low for cases where the object size is close to the gripper’s minimum or maximum opening width (e.g., 96-well plates). This is directly related to requirement R1, where we demand that the stroke of the gripper must span and exceed the whole range of the container diameters. The x-direction tolerance for the Petri dish is low due to its low height.

## C. Grasp Robustness

To test the robustness of a grasp, we measured at what applied force it becomes unstable. To this end, we used Franka Desk to grasp the same containers as in Section IV-B with grasp forces of 20 N (pinch grasps) and 100 N (power grasps), respectively. Then, a force gauge (FK 25, Sauter GmbH, Germany; 25 N maximum force) was attached to

each container with a wire. We pulled the gauge and noted down for the x- and z-direction in the end-effector frame at what force the container started moving or was wrested (i.e., the object cannot escape along the direction of the base (y-axis), so no measurements were taken along this direction). This process was repeated five times. The results are shown in Fig. 11, where the error bars depict the standard deviation of the five measurements. Values exceeding the gauge range are very stable and shown as ”> 25“. One can see that the grasps with a large contact area, such as power grasps, or those relying on a form closure, e.g., side grasps for centrifuge tubes, are very stable. The only combination with a force below 10 N that should be optimized is the zdirection for microcentrifuge tubes.

## D. Benchmark against PaCoMe-like Fingers

To benchmark the fingers we developed based on our taxonomy, we compared their performance in the force robustness measurements against fingers resembling Birglen’s PaCoMe gripper [11]. To this end, we 3D-printed a version of the finger that adopts the dimensions from this publication as closely as possible. We also glued grip tape (Comfort Overgrip, Wilson Sporting Goods Company, USA) to all surfaces used for grasping. The results are shown in Fig. 11 alongside our fingers for a simple comparison. We do not compare the displacement tolerance of both finger pairs because the

© 2023 IEEE. Personal use of this material is permitted. Permission from IEEE must be obtained for all other uses, in any current or future media, including reprinting/republishing this material for advertising or promotional purposes, creating new collective works, for resale or redistribution to servers or lists, or reuse of any copyrighted component of this work in other works. DOI: [10.1109/IROS55552.2023.10342218](https://doi.org/10.1109/IROS55552.2023.10342218)

7

improvements we introduce concern only the grasp stability but not the geometric properties that are the determining quantities behind the displacement measurements.

The Petri dish cannot be lifted because a gripper with a planar interface as the PaCoMe fingers only grasp the loose lid. We can also see that the benchmark performs similarly to our development. In some cases, it performs even better, e.g., the side grasp for cell culture flasks, because the contact area for our fingers is decreased due to the cutouts we use. However, one must note that this is only the case for values higher than 10 N anyway. This tradeoff is acceptable for our case as we do not aim to maximize grasp forces but instead require a stable transport. Contrastingly, for the top grasp of microcentrifuge tubes, the wrest force is significantly increased from 5.0(5) N to 14.9(22) N, i.e., this combination is notably more stable for our fingers.

## V. CONCLUSION

In this paper, we presented 3D-printed fingers for a robotic parallel gripper that can grasp a wide range of vessels in a biological laboratory. We provide a taxonomy of these containers that, combined with the robotic setup used, serves as a guideline for their design. The rapid-prototyping approach applied based on a dual-extrusion 3D print allowed us to test and optimize different design parameters, such as the fingertip and the soft material. Eventually, we presented both qualitative and quantitative examples of their performance in handling relevant containers. This contrasts the original PaCoMe-design in [11], where the author focused on the theoretical derivation of grasping properties and confined himself to qualitative application examples aimed at industrial purposes. The benchmarking experiments show how the modifications we implemented improve the grasping capabilities by enabling the grasp of certain containers at all or with higher robustness.

In the future, we intend to integrate the fingers into typical laboratory workflows to validate their functioning and features in long-term experiments. In particular, combined with Intelligent Robotic Lab Assistants [24], where two arms are mounted on a gantry system, this allows for complex workflows, including pipetting and sample transport along a lab bench. Complementing the hardware solution proposed here with software tools that report failed grasping attempts or reduce sloshing will yield valuable feedback that can be integrated into the control loop.

## ACKNOWLEDGMENT

Please note that S. Haddadin has a potential conflict of interest as a shareholder of Franka Emika GmbH.

## REFERENCES

[1] J. Nowakowska, J. Sobocinska, M. Lewicki, Z. Lema ´ nska, ´ and P. Rzymski, “When science goes viral: The research response during three months of the COVID-19 outbreak,” Biomedicine & Pharmacotherapy, vol. 129, p. 110451, 9 2020, [doi:10.1016/j.biopha.2020.110451.](http://dx.doi.org/10.1016/j.biopha.2020.110451)

[2] P. Courtney and P. G. Royall, “Using robotics in laboratories during the covid-19 outbreak: A review,” IEEE Robotics & Automation Magazine, vol. 28, pp. 28–39, 3 2021, [doi:10.1109/MRA.2020.3045067.](http://dx.doi.org/10.1109/MRA.2020.3045067)

[3] I. Holland and J. A. Davies, “Automation in the life science research laboratory,” Frontiers in Bioengineering and Biotechnology, vol. 8, 11 2020, [doi:10.3389/fbioe.2020.571777.](http://dx.doi.org/10.3389/fbioe.2020.571777)

[4] F. Kong, L. Yuan, Y. F. Zheng, and W. Chen, “Automatic liquid handling for life science,” Journal of Laboratory Automation, vol. 17, pp. 169–185, 6 2012, [doi:10.1177/2211068211435302.](http://dx.doi.org/10.1177/2211068211435302)

[5] K. M. Elkins, “DNA extraction,” Forensic DNA Biology, pp. 39–52, 1 2013, [doi:10.1016/B978-0-12-394585-3.00004-3.](http://dx.doi.org/10.1016/B978-0-12-394585-3.00004-3)

[6] R. Lehmann, J. Severitt, T. Roddelkopf, S. Junginger, and K. Thurow, “Biomek cell workstation: A variable system for automated cell cultivation,” SLAS Technology, vol. 21, pp. 439–450, 6 2016, [doi:10.1177/2211068215599786](http://dx.doi.org/10.1177/2211068215599786).

[7] B. Burger et al., “A mobile robotic chemist,” Nature, vol. 583, pp. 237–241, 7 2020, [doi:10.1038/s41586-020-2442-2.](http://dx.doi.org/10.1038/s41586-020-2442-2)

[8] H. Fleischer et al., “Application of a dual-arm robot in complex sample preparation and measurement processes,” SLAS Technology, vol. 21, pp. 671–681, 10 2016, [doi:10.1177/2211068216637352.](http://dx.doi.org/10.1177/2211068216637352)

[9] C. Piazza, G. Grioli, M. Catalano, and A. Bicchi, “A century of robotic hands,” Annual Review of Control, Robotics, and Autonomous Systems, vol. 2, pp. 1–32, 5 2019, [doi:10.1146/annurev-control-060117-105003](http://dx.doi.org/10.1146/annurev-control-060117-105003).

[10] B. He, S. Wang, and Y. Liu, “Underactuated robotics: A review,” International Journal of Advanced Robotic Systems, vol. 16, 7 2019, [doi:10.1177/1729881419862164](http://dx.doi.org/10.1177/1729881419862164).

[11] L. Birglen, “Enhancing versatility and safety of industrial grippers with adaptive robotic fingers,” 2015 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), pp. 2911–2916, 2015, [doi:10.1109/IROS.2015.7353778](http://dx.doi.org/10.1109/IROS.2015.7353778).

[12] H. Park and D. Kim, “An open-source anthropomorphic robot hand system: HRI hand,” HardwareX, vol. 7, p. e00100, 4 2020, [doi:10.1016/j.ohx.2020.e00100.](http://dx.doi.org/10.1016/j.ohx.2020.e00100)

[13] J. Shintake, V. Cacucciolo, D. Floreano, and H. Shea, “Soft robotic grippers,” Advanced Materials, vol. 30, p. 1707035, 7 2018, [doi:10.1002/adma.201707035.](http://dx.doi.org/10.1002/adma.201707035)

[14] W. Crooks, G. Vukasin, M. O’Sullivan, W. Messner, and C. Rogers, “Fin Ray® effect inspired soft robotic gripper: From the RoboSoft Grand Challenge toward optimization,” Frontiers in Robotics and AI, vol. 3, p. 70, 11 2016, [doi:10.3389/frobt.2016.00070.](http://dx.doi.org/10.3389/frobt.2016.00070)

[15] I. Hussain et al., “Design and prototyping soft–rigid tendon-driven modular grippers using interpenetrating phase composites materials,” International Journal of Robotics Research, vol. 39, pp. 1635–1646, 12 2020, [doi:10.1177/0278364920907697](http://dx.doi.org/10.1177/0278364920907697).

[16] U. Culha, J. Hughes, A. Rosendo, F. Giardina, and F. Iida, “Design principles for soft-rigid hybrid manipulators,” Biosystems and Biorobotics, vol. 17, pp. 87–94, 2017, [doi:10.1007/978-3-319-46460-2 11](http://dx.doi.org/10.1007/978-3-319-46460-2_11).

[17] A. Lavrentieva, “Essentials in Cell Culture,” Cell Culture Technology, pp. 23–48, 2018, [doi:10.1007/978-3-319-74854-2 2.](http://dx.doi.org/10.1007/978-3-319-74854-2_2)

[18] ANSI / SLAS, “ANSI SLAS 1-2004 (R2012) - Footprint dimensions for microplates,” 2011, last retrieved February 13, 2023. [Online]. Available: [https://www.slas.org/SLAS/assets/File/public/standards/ANSI SLAS 1-2004 FootprintDimensions.pdf](https://www.slas.org/SLAS/assets/File/public/standards/ANSI_SLAS_1-2004_FootprintDimensions.pdf)

[19] ——, “ANSI SLAS 3-2004 (R2012) - Bottom outside flange dimensions,” 2011, last retrieved February 13, 2023. [Online]. Available: [https://www.slas.org/SLAS/assets/File/public/standards/ANSI SLAS 3-2004 BottomOutsideFlangeDimensions.pdf](https://www.slas.org/SLAS/assets/File/public/standards/ANSI_SLAS_3-2004_BottomOutsideFlangeDimensions.pdf)

[20] M. R. Cutkosky, “On grasp choice, grasp models, and the design of hands for manufacturing tasks,” IEEE Transactions on Robotics and Automation, vol. 5, pp. 269–279, 1989, [doi:10.1109/70.34763.](http://dx.doi.org/10.1109/70.34763)

[21] S. Haddadin et al., “The Franka Emika robot: A reference platform for robotics research and education,” IEEE Robotics and Automation Magazine, vol. 29, pp. 46–64, 6 2022, [doi:10.1109/MRA.2021.3138382.](http://dx.doi.org/10.1109/MRA.2021.3138382)

[22] J. Ringwald et al., “Towards task-specific modular gripper fingers: Automatic production of fingertip mechanics,” IEEE Robotics and Automation Letters, pp. 1–8, 2023, [doi:10.1109/LRA.2023.3241757.](http://dx.doi.org/10.1109/LRA.2023.3241757)

[23] J. W. Jaeger et al., “Automated device for uncapping multiple-size bioanalytical sample tubes designed to reduce technician strain and increase productivity,” SLAS Technology, vol. 26, pp. 320–326, 6 2021, [doi:10.1177/2472630320967622](http://dx.doi.org/10.1177/2472630320967622).

[24] D. Knobbe, H. Zwirnmann, M. Eckhoff, and S. Haddadin, “Core processes in intelligent robotic lab assistants: Flexible liquid handling,” 2022 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), pp. 2335–2342, 2022, [doi:10.1109/IROS47612.2022.9981636](http://dx.doi.org/10.1109/IROS47612.2022.9981636).

© 2023 IEEE. Personal use of this material is permitted. Permission from IEEE must be obtained for all other uses, in any current or future media, including reprinting/republishing this material for advertising or promotional purposes, creating new collective works, for resale or redistribution to servers or lists, or reuse of any copyrighted component of this work in other works. DOI: [10.1109/IROS55552.2023.10342218](https://doi.org/10.1109/IROS55552.2023.10342218)

8
