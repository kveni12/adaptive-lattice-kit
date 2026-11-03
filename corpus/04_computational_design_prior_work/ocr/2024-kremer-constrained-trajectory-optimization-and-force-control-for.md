www.nature.com/scientificreports

scientific reports

**OPEN**

Q Check for updates

# Constrained trajectory optimization and force control for UAVs with universal jamming grippers

**Paul Kremer**<strong><sup>1</sup></strong>**, Hamed Rahimi Nohooji**<strong><sup>1</sup></strong><sup>\*</sup> **& Holger Voos**<strong><sup>1,2</sup></strong>

**This study presents a novel framework that integrates the universal jamming gripper (UG) with unmanned aerial vehicles (UAVs) to enable automated grasping with no human operator in the loop. Grounded in the principles of granular jamming, the UG exhibits remarkable adaptability and proficiency, navigating the complexities of soft aerial grasping with enhanced robustness and versatility. Central to this integration is a uniquely formulated constrained trajectory optimization using model predictive control, coupled with a robust force control strategy, increasing the level of automation and operational reliability in aerial grasping. This control structure, while simple, is a powerful tool for various applications, ranging from material handling to disaster response, and marks an advancement toward genuine autonomy in aerial manipulation tasks. The key contribution of this research is the combination of a UG with a suitable control strategy, that can be kept relatively straightforward thanks to the mechanical intelligence built into the UG. The algorithm is validated through numerical simulations and virtual experiments.**

The evolution of UAVs over the past decade has significantly transformed the landscape of numerous scientific and industrial domains<sup>1–4</sup>. Initially envisioned as aerial sensors, UAVs demonstrated unparalleled utility in surveillance<sup>5,6</sup>, forest fire monitoring<sup>7</sup>, building inspection<sup>8,9</sup>, forestry<sup>10</sup> and terrain mapping<sup>11</sup> due to their agility and accessibility to challenging environments<sup>12,13</sup>. However, despite their remarkable success in sensing and monitoring, UAVs initially struggled in scenarios that demanded physical interaction with the environment.

Emerging as a solution, the field of aerial manipulation sought to equip UAVs with robotic manipulators<sup>14–16</sup> and claw-like grippers<sup>17–19</sup>. This marked the beginning of a new era where UAVs could engage in tasks requiring direct physical contact<sup>20</sup>. However, these traditional claw-like rigid grippers required precise alignment and positioning relative to the target object<sup>21</sup>. Even minor deviations could prevent successful grasping, making them susceptible to inaccuracies and necessitating exhaustive grasp analysis.

Soft aerial grasping emerged as an evolution to address the challenges posed by traditional grasping mechanisms. Soft grippers, with their adaptability and compliance, can seamlessly fit various object geometries, significantly minimizing the need for detailed grasp analysis<sup>22–26</sup>. Inherent to soft robotics is their lightness and versatility thanks to the passive intelligence baked into their mechanical structure. Not only does this reduce the mechanical impact during interactions but it also makes the grippers particularly suitable for aerial applications. The inherent compliance of soft robotics presents an innovative solution to the difficulties related to tolerance in object grasping<sup>25</sup>. Their ability to passively conform to objects leverages the concept of morphological computation, where the gripper’s passive mechanical structures supplement the role of active controls<sup>27,28</sup>.

A particular type of soft gripper was introduced in<sup>29</sup>, called the universal jamming gripper (UG). The UG is based on the principle of granular jamming where certain materials transition from a fluid- to a solid-like state when subjected to external pressure<sup>30</sup>. This unique mechanism allows particles to flow and take arbitrary shapes, then solidify in place under external pressure<sup>31</sup>. The UG’s lightweight composition features a membrane filled with such a material that hardens under vacuum, establishing a firm grasp on the englobed object via a combination of suction, physical interlocking, and friction. Unlike many other soft grippers, the UG is specially crafted to engage with a wide array of object geometries<sup>32–34</sup> and delicate manipulations<sup>35</sup>. Its symmetric design,

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280"><sup>1</sup>Automation & Robotics Research Group, Interdisciplinary Centre for Security, Reliability and Trust (SnT), University of Luxembourg, Esch‑sur‑Alzette, Luxembourg. <sup>2</sup>Faculty of Science, Technology and Medicine (FSTM), University of Luxembourg, Esch‑sur‑Alzette, Luxembourg. \*email: hamed.rahimi@uni.lu</span></small>

Scientific Reports | (2024) 14:11968

| https://doi.org/10.1038/s41598-024-62416-1

natureportfolio

1

www.nature.com/scientificreports/

omnidirectional grasping capabilities, and passive compliance sidestep some of the complexities inherent to traditional grippers, giving room to simpler control strategies.

Guidance and control strategies are the foundational pillars in aerial manipulation literature. Typically, trajectory generation and low-level tracking control are used to meet the mission requirements<sup>36,37</sup>. The complexity of the tracking controller generally depends on the type of aerial manipulator. AMs equipped with heavy serial link manipulators require their dynamics to be taken into account<sup>38</sup>. In contrast, simple claw-like grippers can often be treated as an unknown disturbance, effectively handled by common model-free robust control schemes such as PID or SMC. Trajectory generation often distinguishes between global and local trajectories, where global trajectories require path planning utilizing some form of map representation<sup>37</sup>. Local, short-term, trajectory generation is frequently formulated as an optimization problem, specifically adapted to the nature of the mission. For instance, B-spline and sequential quadratic programming were used in<sup>39</sup> to generate minimumtime trajectories. Real-time minimal jerk trajectories for aerial perching were shown in<sup>40</sup>, while multi-objective optimization-based trajectory planning was demonstrated in<sup>41</sup>. Dynamic artificial potential fields were used to follow a moving ground target in<sup>42</sup>. Lastly, stochastic model predictive control (MPC) and dynamic movement primitives were applied in<sup>43</sup> and<sup>44</sup>.

MPC is a control strategy that leverages online optimization techniques to compute optimal control inputs over a receding horizon according to a given objective function. It was used with great success in many domains<sup>45,46</sup> thanks to its ability to work with non-linear system models and its ability to respect arbitrary constraints. A common problem of this technique is the computational burden related to the optimization step, which was especially problematic for systems exhibiting fast dynamics with limited compute resources (e.g., UAVs). However, in recent years, embedded systems have become more powerful, and optimization algorithms have become more efficient<sup>47</sup>. In UAV trajectory generation, MPC can fully exploit the system’s dynamics while respecting constraints imposed by the environment and the manipulation task. Its ability to handle multi-ple (potentially conflicting) objectives and  its robustness to dynamical uncertainties thanks to the receding horizon approach, makes it a prime candidate for local trajectory generation.

Our previous work<sup>34</sup> experimentally validated the UG’s grasping capabilities on a real UAV in an open-loop setup, highlighting the benefits of an automated approach. The reliance on a human in the loop inherently limits the scalability and adaptability of UAV operations in grasping tasks. Addressing this shortcoming, this study melds the inherent passive intelligence of the gripper with a simple, robust control scheme, marking a significant leap towards fully automated grasping.

The main objective of this paper is to introduce a novel control architecture for aerial grasping with soft jamming grippers, addressing the prevalent challenges in UAV deployments for material handling and grasping tasks. This initiative is realized by customizing a soft universal jamming gripper for aerial grasping and developing a model predictive controller to constrain the UAV’s motion while enhancing operational autonomy and safety. The contributions of this research encompass:

Formulation and implementation of a constrained path planning algorithm, specifically designed for navigating UAVs in complex aerial environments, utilizing model predictive control (MPC) adapted to the UG.

• Integration and application of a force control strategy, ensuring both efficacy and robustness in grasping operations.

• Presentation and validation of a scenario that showcases the framework’s efficacy, contributing to elevating the level of autonomy in aerial grasping tasks, verified through simulations and virtual experiments.

The salient features of this framework are its simple structure, straightforward architecture, and the synergetic effects between the control system and the passive intelligence of the UG to solve an otherwise complex problem.

The paper is structured as follows: We begin by articulating the problem statement and outlining the necessary technical background, followed by a deep dive into MPC where we elaborate on its formulation and adaptations tailored for the proposed grasping mechanism. Next, we introduce the force control strategy that dictates the gripping actions, ensuring both secure and reliable grasping. After this, we present the numerical simulation process, followed by a description of the virtual experiments conducted to validate our framework, highlighting the simulations and results that underscore the effectiveness of our approach. We then discuss and interpret the findings, explore their implications, and suggest future research directions. Finally, we conclude by summarizing the key takeaways of our research.

## Problem statement and preliminaries

## Problem statement

The main objective of this research is to enhance autonomy in aerial grasping tasks involving a UAV equipped with a UG. Achieving this autonomy necessitates overcoming several challenges:

Optimal Approach Planning. The UAV, armed with a UG, must efficiently navigate toward the target object in cluttered and potentially changing environments. The planning algorithm should be robust, adaptable, and capable of handling real-time environmental perturbations, ensuring that the UAV can modify its trajectory dynamically to avoid obstacles and save energy.

Effective grasping The grasping mechanism utilizes particle jamming and a soft membrane to establish a firm yet gentle grasp on the target object as depicted in Fig. 1a–c. The control strategies employed should control the activation force, mitigating the risks of damage during the interaction. Further, make sure that contact is maintained during the closing transition of the gripper, a necessary condition for a strong grasp. Moreover, it has to deal with the changing physical properties during the jamming transition of the gripper (from soft to rigid).

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

natureportfolio

2

www.nature.com/scientificreports/

timeline

![Image block](doc:477bc10/tier:standard/page:3/block:3)

Figure 1.   Schematics of autonomous grasping setup with a UG-equipped UAV. (1) The UAV approaches the payload avoiding all obstacles by tracking the MPC-generated trajectory. The payload’s position is roughly known, and then refined as it appears in the FoV of the camera. (2) As the gripper makes contact with the payload, the grasping procedure is started and the UAV switches into force control mode (SMC). (3) Once a reliable grasp is established, the UAV departs with the payload. (4) Upon reaching its destination, the payload is released. (a) The membrane is filled with air and a granular material. (b) An activation force pushes the membrane against the target, partially englobing the object. (c) Air is removed from the membrane. It shrinks and jams the particles, turning itself into a solid-like state. The contact force has to be maintained during this transition to establish a reliable grasp. (d) The resulting friction, geometric interlocking, and suction create a firm grasp. An integrated load cell measures the weight of the payload, used as feed-forward in the control architecture. (e) Pumping air into the membrane releases the object.

Adaptability post-grasping Following the capture of the payload, the UAV, in its role as an aerial manipulator (AM), must efficiently transport the payload to a designated location. This phase leverages the payload’s measured mass as a feed-forward element in the AM’s control system for rapid adjustment, Fig. 1d. This swift recalibration, essential for maintaining flight stability under increased weight, ensures safe and effective delivery.

The overarching goal is to craft a comprehensive control framework that synergizes with the innovative mechanics of the UG, resulting in a fully automated aerial grasping system. This framework should be capable of navigating the complexities of real-world environments, ensuring the seamless execution of aerial grasping tasks from approach to object retrieval and final deposition. The proposed framework and its integral components, aimed at solving the outlined problems, will be evaluated through numerical simulations and virtual experiments to validate their effectiveness and applicability in practical scenarios. The envisioned automated grasping setup is depicted in Fig. 1.

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

nature portfolio

3

www.nature.com/scientificreports/

## UG modeling

This section summarizes crucial insights into the modeling of the UG, laying the foundation for the virtual experiments discussed later in the manuscript. For an in-depth exploration of the UG’s design, fabrication, integration, modeling, and experiments on a ${ \hat { \mathrm { U } } } \mathrm { A V } ,$ readers are directed $\mathbf { t o } ^ { 3 4 }$

Key to the UG’s capabilities is its ability to shift from a soft to a rigid state, see Fig. 1b–c. This adaptability significantly enhances the robustness of aerial manipulation tasks. Notably, the UG’s ability to adapt to various object geometries negates the need for precise control based on object orientation, thereby drastically simplifying the control complexity.

To render the UG’s behavior in robotic simulators, we propose the contact model in Fig. 2. This model melds two non-linear compression springs, $k _ { l m p }$ and $k _ { a i r }$ . The former captures the lumped stiffness of the jammed filler material, while the latter encapsulates the dynamics of the air-filled membrane during contact which embodies numerous parameters, including the effective contact area and the non-linear elastic behavior of the membrane, a depiction akin to an air spring as cited $\mathrm { i n ^ { 4 8 } }$ . However, pinpointing a precise model proves challenging, and offers limited practical utility in this context.

We employed non-linear regression analysis to identify the interrelation between the depth of entrance x, the payload diameter $D ,$ and the resultant elastic force $F _ { a i r }$ . Concurrently, the system’s lumped elastic force is denoted as $F _ { l m p } ( x )$ . The combined elastic force $F _ { u g }$ is then derived from the equation

$$
F _ {u g} = F _ {a i r} (h (x), D) + F _ {l m p} (h (x - x _ {a})),\tag{1}
$$

where h(y) represents the compression-only action of the springs, defined as $h ( y ) = 0 \mathrm { i f } y < 0 ,$ and $h ( y ) = y   \mathrm { i f }$ $y \geq 0 .$

The free length $x _ { a } ,$ which depends on the normalized free volume $\beta ,$ follows the linear mapping $x _ { a } = x _ { a } ^ { u } \cdot \beta .$ Here, $, x _ { a } ^ { u } ,$ determined experimentally to be 40.8 mm, denotes the minimal volume that the filler material occupies in the jammed state. $, \beta$ serves as a pivotal parameter in the model, representing the ratio of the current free volume to the maximum free volume within the membrane. It operates as a dynamic entity, delineating the transitions between the gripper’s fluidic and rigid states, thereby facilitating the control and adaptation of the UG to various object geometries. In the s-domain, $\beta$ is described by the equation

$$
\beta (s) = \frac {R (s)}{1 + s T},\tag{2}
$$

with $R ( s )$ serving as a unit step, s representing the Laplace variable, and T denoting the system’s time constant, approximated as $4 . 3 \; \mathrm { s } ^ { 3 4 }$ . Variable $\beta$ discerns three discrete states, outlined as

$$
k _ {g r} (\beta) = \left\{ \begin{array}{l l} \text {closed / jammed} & \text {if} \beta \leq 1 \%, \\ \text {opened / fluidized} & \text {if} \beta \geq 99 \%, \\ \text {in transition} & \text {otherwise}, \end{array} \right.\tag{3}
$$

highlighting the system’s increased stiffness as $\beta$ approaches zero. This contact model is pivotal in developing a digital copy of the UG for robotic simulators such as Gazebo.

## UAV modeling

The optimal trajectory of the AM is determined by balancing multiple objectives:

![Image block](doc:477bc10/tier:standard/page:4/block:16)

Figure 2.   UG contact model. (a) Semantic model of the UG showing its soft (fluidic) state, and its rigid (closed) state. (b) The corresponding model delineates the membrane into two components: the air-filled elastic part and the system’s remainder (filler material and structural components), represented as compression springs $k _ { a i r }$ and $k _ { l m p }$ in a parallel configuration. (c) The derived simulated system encompasses a disk (body) with a mass m, coupled to a prismatic joint with finite, state-dependant travel, governed by the combined elastic force $F _ { u g }$ that substitutes the parallel spring arrangement.

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

nature portfolio

4

www.nature.com/scientificreports/

1. Energy efficiency: Minimize control effort to ensure the path is energetically cost-effective.

2. Visual servoing: Maintain the targeted object within the camera’s field of view for accurate localization.

3. Grasping approach: Initially, maintain a distance $z _ { \mathrm { g r a b } }$ from the floor to prevent collision with the payload and other objects during the approach. Subsequently, when close, descend following a near-vertical path to engage the gripper with the payload.

For the problem visualized in Fig. 1, the following state vector is defined

$$
\boldsymbol {x} = \left(^ {\mathrm{W}} \boldsymbol {p}, ^ {\mathrm{B}} \boldsymbol {v}\right) \in \mathbb {R} ^ {8},\tag{4}
$$

with $\begin{array} { r } { { \bf \nabla } ^ { \sf W } { \pmb { p } } = ( x , y , z , \psi ) , } \end{array}$ , and $\begin{array} { r } { ^ { \mathbb { B } } \pmb { \nu } = ( \nu _ { x } , \nu _ { y } , \nu _ { z } , \nu _ { \psi } ) , } \end{array}$ , where $^ { w } p$ is the position, ψ the yaw angle of the UAV, and $\mathtt { ^ B } _ { \pmb { \gamma } }$ the velocity of the robot. The superscript indicates the frame of reference: W for world and B for body. Lastly, z is defined as the vector of parameters which includes

$$
\boldsymbol {z} = \left(^ {\mathbb {W}} \boldsymbol {p} _ {\text {ref}}, v _ {0}, v _ {N}, ^ {\mathbb {W}} \boldsymbol {p} _ {\text {vis}}, c _ {l o c k}, z _ {s a f e}, \boldsymbol {o} _ {1}, \dots , \boldsymbol {o} _ {N _ {0}}\right) \in \mathbb {R} ^ {1 1 + 4 N _ {0}},\tag{5}
$$

5

with $\boldsymbol{p}_{\mathrm{ref}}=\left(x_{\mathrm{ref}}, y_{\mathrm{ref}}, z_{\mathrm{ref}}, \psi_{\mathrm{ref}}\right), \boldsymbol{p}_{\mathrm{vizs}}=\left(u_{\mathrm{ref}}, v_{\mathrm{ref}}, w_{\mathrm{ref}}\right)$ , and $\pmb { o } _ { \downarrow } = \left( o _ { x , i } , o _ { y , i } , o _ { s x , i } , o _ { s y , i } \right)$ , where $\mathtt { W } _ { \pmb { p } _ { \mathtt { r e f } } }$ is the desired position of the $\mathrm{UAV}, \boldsymbol{p}_{\mathrm{Vis}}$ is the visual target location (point of interest), v0 and vN are the desired velocity at the start, resp., at the end of the horizon, $c _ { l o c k }$ is the binary state indicating whether the visual lock has been acquired or not $( \mathbf { i . e . } ,$ whether a visual target is present), $z _ { s a f e }$ designates the safety altitude and $O _ { ( \cdot ) , i }$ represents the xy-centerpoint and minor and major axis of the i’th (out of $\left[ N _ { o } \right)$ ellipsoidal obstacles. The separation of the visual target and the desired position in combination with $c _ { l o c k }$ gives a great deal of flexibility. By having $\mathbf { \hat { p } } _ { \mathrm { r e f } } \neq \mathbf { \hat { p } } _ { \mathrm { v i s } }$ the AM can be tasked to explore the vicinity of the object of interest while keeping it in the field of view of the sensor. At the same time, the sensor lock can be disabled by setting $c _ { l o c k } = 0$ to prevent the controller from tracking the target in certain cases $( \mathbf { e . g . }$ , when moving to the drop-off area). For the actual grasping, $\mathtt { W } \pmb { \mathscr { p } } _ { \mathtt { r e f } } \approx \mathtt { W } \pmb { \mathscr { p } } _ { \mathtt { v i s } }$ as the visual target position generally corresponds to the payload position.

Regarding the state dynamics, we propose a basic kinematic UAV hover model, that represents a great simplification of the actual UAV dynamics. High-performance applications generally require more faithful models, however, our main concern is to generate a feasible trajectory that the relatively slow-flying UAV can track. This simple model has the advantage of being easily identifiable and relatively lightweight from a computational point of view. The state dynamics are thus defined as follows:

$$
f (\boldsymbol {v}, \boldsymbol {u}) = \left\{ \begin{array}{l} ^ {\mathrm{W}} \dot {\boldsymbol {p}} = \binom {{^ {\mathrm{W}} \boldsymbol {R} _ {\mathrm{B}} (\psi) ^ {\mathrm{B}} \boldsymbol {v} _ {[ \mathrm{xyz} ]}}} {_ {\mathrm{B}} \boldsymbol {v} _ {[ \psi ]}}, \\ ^ {\mathrm{B}} \dot {\boldsymbol {v}} = \frac {1}{\tau} \big (\boldsymbol {u} \odot \boldsymbol {k} - ^ {\mathrm{B}} \boldsymbol {v} \big), \end{array} \right.\tag{6}
$$

where $^ { \mathbb { W } } \pmb { R } _ { \mathbb { B } } \in S O ( 3 )$ is the rotation from frame B to W, ⊙ designates the component-wise vector multiplication and the subscript in brackets indicates the components of the respective vector, $\mathrm { e . g . ,   ^ { \mathrm { B } } \pmb { \mathscr { v } } _ { [ \mathrm { x y z } ] } \in \mathbb { R } ^ { 3 } }$ indicates the $x , y , z$ components $\mathbf { o f } ^ { \mathbb { B } } \pmb { \nu } \in \mathbb { R } ^ { 4 }$

The gain $k _ { i }$ and time constants $\tau _ { i }$ of the system were determined from the simulated AM with classical step response tangent method:

$$
\tau_ {i} = \frac {3}{2} \left(t _ {y = 63 \%} - t _ {y = 28 \%}\right),\tag{7a}
$$

$$
k _ {i} = \frac {y (\infty)}{u (\infty)}.\tag{7b}
$$

The results of the system identification are given in Table 1.

## Trajectory optimization using model predictive control

The MPC-based trajectory generation subsystem calculates the optimal velocity commands based on the cost function J developed hereafter. This subsystem is embedded in the AM controller as shown in Fig. 3.

## Problem formulation

The discrete-time optimization problem formulation is given $\mathrm { { b y } ^ { 4 9 } \mathrm { { : } } }$

| direction | k<sub>i</sub> | τ<sub>i</sub> (s) |
| --- | --- | --- |
| x | 1.0 | 0.51 |
| y | 1.0 | 0.51 |
| z | 1.0 | 0.40 |
| ψ | 1.0 | 0.54 |

Table 1.   Identified time constants and gains of the simulated first-order AM system.

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

natureportfolio

www.nature.com/scientificreports/

![Image block](doc:477bc10/tier:standard/page:6/block:2)

Figure 3.   The control architecture consists of a force control subsystem and the MPC trajectory generator orchestrated by the mission planner (a state machine). Depending on the state of the mission, ζ switches between the force tracking and the trajectory tracking control modes. Both control modes share a common lowlevel controller made from the sliding-mode altitude controller and the xy-position controller (cascading PID controller). The force controller commands a cumulative force u<sub>T</sub> to minimize the error e<sub>f</sub> via an intermediate altitude error $e _ { z } .$ The trajectory controller feeds velocity commands to the low-level controller. Furthermore, it takes the measured weight of the payload as a feed-forward signal to quickly adapt to the changed dynamics. The gripper controller closes the gripper by emitting $u _ { c l o s e }$ once a steady state is reached. The mission planner keeps track of all states and executes the mission.

$$
\underset {\boldsymbol {x}, \boldsymbol {u}} {\text {Minimize}} \sum_ {n} J (\boldsymbol {x} _ {n}, \boldsymbol {u} _ {n}) + E (\boldsymbol {x} _ {N})\tag{8a}
$$

$$
\text {subject to:}
$$

$$
\boldsymbol {x} (0) = \boldsymbol {x} _ {0}\tag{8b}
$$

$$
\boldsymbol {x} _ {n + 1} = f (\boldsymbol {x} _ {n}, \boldsymbol {u} _ {n}, t)\tag{8c}
$$

$$
\boldsymbol {u} _ {n} \in U _ {n}\tag{8d}
$$

$$
H _ {n} (\boldsymbol {x} _ {n}, \boldsymbol {u} _ {n}) \leq 0\tag{8e}
$$

$$
H _ {N} (\boldsymbol {x} _ {N}) \leq 0\tag{8f}
$$

$$
n \in \{1, \dots , N \}\tag{8g}
$$

where J and E are the stage and terminal costs, respectively. $H _ { n }$ and H<sub>N</sub> represent general inequality constraints, f are the system dynamics (6), n is the stage number with a total of N stages in the control horizon, and u are the control inputs.

Within this work, the proximal averaged Newton-type method for optimal control (PANOC) algorithm<sup>49</sup> is used to solve the non-convex optimal control problem (OCP) that is part of the non-linear MPC formulation. The PANOC algorithm solves the fixed-point equations with a fast converging line-search, single direct shooting method. The algorithm, being a first-order method, is particularly well suited for embedded onboard applications with limited memory and compute power and generally outperforms sequential quadratic programming (SQP) methods.

**Remark 1** The solution to problem (8) is only optimal within the fixed-length moving horizon. Globally seen, the output, i.e., the trajectory, can be suboptimal, even with a risk of getting trapped in a local minimum.

## Cost function: perception

For a safe and reliable approach, the targeted object should preferably stay in the field of view (FoV) of the AM. Herein, we follow the development $\mathrm { i n } ^ { 5 0 ^ { \circ } }$ to impose this behavior on the AM. Imposing this as a hard constraint

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

nature portfolio

6

www.nature.com/scientificreports/

would in many cases lead to an infeasible problem. By softening those constraints, the MPC gets the flexibility to find a solution that is a more favorable compromise between the objectives, e.g., saving energy at the expense of slightly violating the perception constraint.

The violation of a constraint is a binary state; either it is violated ’1’, or not ’0’. If it is, there is a non-zero cost associated with it, which incentivizes the optimizer to find a solution that satisfies the constraint. That binary behavior is akin to the Heaviside step function

$$
H (x) = \left\{ \begin{array}{l} 1, x > 0, \\ 0, \text {otherwise}, \end{array} \right.\tag{9}
$$

However, its discontinuous nature makes it unsuitable for numerical optimization. Better candidates are found in the family of logistic functions. Herein we use the sigmoid function instead of the Heaviside step function as it is continuously differentiable over its entire domain. The sigmoid function is defined as

$$
\sigma \left(x, x _ {0}, k _ {s}, k _ {g}\right) = \frac {k _ {g}}{1 + \exp \left(- k _ {s} (x - x _ {0})\right)},\tag{10}
$$

where $k _ { s }$ defines the steepness of the transition between 0 and $k _ { g } .$ The parameter $x _ { 0 }$ defines the center point of the transition, $\mathrm { i . e . , } \sigma \left( x , \bar { x _ { 0 } } , k _ { s } , k _ { g } \right) = k _ { g } / 2   \mathrm { f o r }   x = x _ { 0 } .$ . Based on the sigmoid function, the unit pulse function is defined as

$$
\operatorname{pulse} \left(x, k _ {s}, k _ {g}\right) = 4 k _ {g} \sigma \left(x, x _ {0} = 0, k _ {s}, k _ {g} = 1\right) \left(1 - \sigma \left(x, x _ {0} = 0, k _ {s}, k _ {g} = 1\right)\right).\tag{11}
$$

To satisfy the perception constraints, the MPC has to ensure that the centroid of the target object stays within the image plane of the camera as depicted in Fig. 4. The formulation herein does not force the MPC to keep the target in the center of the image plane and thus avoids unnecessary movements, keeping the AM more stable.

The object detection pipeline provides the position of the target object in world coordinates denoted as $\bar { \boldsymbol { \mathbb { W } } } _ { \pmb { \mathscr { P } } _ { \mathrm { v i s } ^ { \star } } }$ resp., in local camera frame C as ${ } ^ { \complement } \pmb { p } _ { \mathtt { v i s } } = \left( { } ^ { \mathtt { W } } \pmb { T } _ { \mathtt { B } } { } ^ { \mathtt { B } } \pmb { T } _ { \mathtt { C } } \right) ^ { - 1 } { } ^ { \mathtt { W } } \pmb { p } _ { \mathtt { v i s } } ,$ with $\dot { \pmb { T } } \in S E ( 3 )$ being the transformation matrix between the frames in super-, resp., subscript. Its coordinates s in the virtual image plane are then obtained with the help of the following relationship:

$$
\boldsymbol {s} \big (^ {\mathrm{C}} \boldsymbol {p} _ {\text {vis}} \big) = \binom{\mathrm{^C} \boldsymbol {p} _ {\text {vis}[ x ]} / ^ {\mathrm{C}} \boldsymbol {p} _ {\text {vis}[ z ]}}{\mathrm{^C} \boldsymbol {p} _ {\text {vis}[ y ]} / ^ {\mathrm{C}} \boldsymbol {p} _ {\text {vis}[ z ]}}.\tag{12}
$$

Equation (12) has a singularity at $\begin{array} { r } { ^ { \mathbb { C } } \pmb { \mathscr { p } } _ { \mathtt { v i s }   [ z ] } = 0 . } \end{array}$ In practice, this is not an issue since the distance from the camera to the target can never be zero (the RealSense D435 has a minimal distance of 8 cm). Taking this into account, Eq. (12) is conditioned to eliminate the singularity at ${ } ^ { \mathbb { C } } \pmb { \mathscr { p } } _ { \mathtt { v i s } [ z ] } = 0$ as follows:

$$
\boldsymbol {s} (^ {\mathrm{C}} \boldsymbol {p} _ {\mathrm{vis}}) = \binom{\mathrm{C} \boldsymbol {p} _ {\mathrm{vis} [ x ]} / z ^ {*}}{\mathrm{C} \boldsymbol {p} _ {\mathrm{vis} [ y ]} / z ^ {*}},\tag{13a}
$$

$$
z ^ {*} = ^ {\mathrm{C}} \boldsymbol {p} _ {\mathrm{vis}[ z ]} + s _ {p},\tag{13b}
$$

where $s_{p} = \mathrm{pulse}\left( x = \mathrm{c}\boldsymbol{p}_{\mathrm{v}\perp\mathrm{s}[z]}, x_{0} = 0, k_{s} = 80, k_{g} \right)$ and therefore lim $\begin{array} { r } { { \scriptstyle \mathbb { C } _ { \pmb { p } _ { \mathtt { v i s } [ z ] } \to \pmb { 0 } } }   z ^ { * } = k _ { g } , } \end{array}$ with $k _ { g }$ being a very small positive number.

The inequality constraints that keep s in the FoV of the camera (defined by $\alpha _ { h }$ and $\alpha _ { \nu } )$ are thus $| \pmb { s } _ { [ x ] } | < \tan \frac { \alpha _ { h } } { 2 }$ and $\begin{array} { r } { | \pmb { s } _ { [ y ] } | < \tan \frac { \dot { \alpha } _ { \nu } } { 2 } , } \end{array}$ or more conveniently expressed as an inequality that restricts s to lay within an ellipsoid centered around 0 defined by its minor and major axis $h = \tan \alpha _ { h }$ and $w = \tan \alpha_{v}$ such that

![Image block](doc:477bc10/tier:standard/page:7/block:17)

Figure 4.   The UAV’s camera detects the payload in green and assigns it a position within its frame of reference. The centroid of the payload is projected back into the camera’s image plane, where it is assigned the coordinates $s _ { x }$ and $s _ { y } ,$

7

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

nature portfolio

www.nature.com/scientificreports/

$$
\frac {\boldsymbol {s} _ {[ x ]} ^ {2}}{(w / 2) ^ {2}} + \frac {\boldsymbol {s} _ {[ y ]} ^ {2}}{(h / 2) ^ {2}} <   1.\tag{14}
$$

By making use of the sigmoid logistic function, (14) becomes

$$
c _ {p, 1} \left(^ {\mathrm{C}} \boldsymbol {p} _ {\text {vis}}\right) = \sigma \left(\frac {\boldsymbol {s} _ {[ x ]} ^ {2}}{(w / 2) ^ {2}} + \frac {\boldsymbol {s} _ {[ y ]} ^ {2}}{(h / 2) ^ {2}}, 1, k _ {s 1}, k _ {g 1}\right).\tag{15}
$$

Eq. (15) has, however, two problems; first, it represents a double elliptical cone, i.e., the constraint is satisfied even if the target is behind the camera, second, $\bar { \nabla c _ { p , 1 } } \approx 0$ in regions where the constraint is violated, which makes recovering from constraint violations unlikely. The solution to the first problem is to add a constraint that guarantees $^ { \mathbb { C } } \pmb { \mathscr { p } } _ { \mathrm { v i s   [ } z \mathrm { ] } } > 0$ (target in front of the camera), resp. $c _ { p , z } = \sigma \left( - ^ { \mathbb { C } } \pmb { p } _ { \mathtt { v i s } [ z ] } , 0 , k _ { s 2 } , k _ { g 2 } \right)$ , which extends (15) to become

$$
c _ {p, 2} (^ {\mathrm{C}} \boldsymbol {\mathcal {P}} _ {\mathrm{vis}}) = c _ {p, z} + c _ {p, 1} (1 - c _ {p, z}).\tag{16}
$$

Lastly, a quadratic term and a bias term are added to the formulation such that the gradient of non-compliant regions fulfills $\nabla c _ { p } > 0 ;$

$$
c _ {p} \left(^ {\mathrm{C}} \boldsymbol {p} _ {\text {vis}}\right) = c _ {p, 2} \left(1 + k _ {g} \left\| \left( \begin{array}{c} ^ {\mathrm{C}} \boldsymbol {p} _ {\text {vis} [ x ]} \\ ^ {\mathrm{C}} \boldsymbol {p} _ {\text {vis} [ y ]} \\ c _ {p, z} ^ {\mathrm{C}} \boldsymbol {p} _ {\text {vis} [ z ]} \end{array} \right) \right\| ^ {2} + c _ {p, z} \cdot \text {pulse} \left(\left(^ {\mathrm{C}} \boldsymbol {p} _ {\text {vis} [ x ]}\right) ^ {2}, 0, k _ {s 3}, k _ {g 3}\right)\right).\tag{17}
$$

The quadratic term includes the condition $c _ { p , z }$ such that the distance of the target from the camera in the positive z-direction is not penalized. The bias term in form of the pulse function gives the optimizer an extra incentive to turn the UAV towards the target. The constraint function (17) is included as perception cost function

$$
J _ {P} (\boldsymbol {x}) = k _ {P} \cdot c _ {l o c k} \cdot c _ {p},\tag{18}
$$

in (8), where $k _ { P }$ is a positive weight and $c _ { l o c k } \in \{ 0 , 1 \}$ accommodates for the case where no target is detected, and the perception cost should consequently be ignored. This also accounts for cases where the UAV loses sight of the visual target, $e . \mathfrak { g } . ,$ due to an obstacle blocking the line of sight with the target.

## Cost function: tracking

During approach and departure, the AM is commanded to reach a given target position $\mathtt { W } _ { \pmb { \mathscr { p } } _ { \mathtt { r e f } } }$ and yaw angle $\psi _ { r e f }$ with its current position and orientation given by $^ { w } \pmb { p }$ and $\psi .$ Herein, a cost function is created that encourages the UAV to approach the commanded location for translation and rotation, starting with the latter.

The yaw angle error $\psi _ { e r r } = \psi _ { r e f } - \psi$ is not a useful quantity to feed into the OCP due to the discontinuity at $0 ^ { \circ }$ resp. 360◦. Instead, the orientation is encoded in the two-dimensional direction vector

$$
\boldsymbol {q} (\psi) = \binom{\cos \psi}{\sin \psi},\tag{19}
$$

with the orientation error being

$$
\boldsymbol {q} _ {\mathrm{err}} (\boldsymbol {x}) = \frac {1}{2} \big (\boldsymbol {q} _ {\mathrm{ref}} \big (\psi_ {\mathrm{ref}} \big) - \boldsymbol {q} (\psi) \big).\tag{20}
$$

Likewise, the position error is defined as

$$
\boldsymbol {p} _ {\text {err}} = ^ {W} \boldsymbol {p} _ {\text {ref}} - ^ {W} \boldsymbol {p}.\tag{21}
$$

Lastly, to have some control over the velocity at the start v<sub>0</sub> and the end v<sub>N</sub> of the horizon, the following quantity is defined

$$
\nu_ {r e f} = (1 - \alpha) \nu_ {0} + \alpha \nu_ {N},\tag{22a}
$$

$$
\boldsymbol {v} _ {e r r} = \left\| ^ {\mathrm{B}} \boldsymbol {\nu} \right\| - \boldsymbol {v} _ {r e f},\tag{22b}
$$

$$
\alpha = n / N,\tag{22c}
$$

where N is the number of states, and n is the current stage. The velocity at each stage of the moving horizon is changed linearly between $\nu _ { 0 }$ at the beginning to v<sub>N</sub> at the end to incentivize a gradual (linear) change of velocity and thus avoid an aggressive braking maneuver when approaching the commanded location.

The cost function $J _ { T }$ associated with the position tracking is composed by (19), (22) and (21). To account for the varying objectives of that cost function, $c _ { l o c k }$ is defined to switch between either the tracking of the reference angle or the targeted object via the perception constraint. The cost equation to include in (8) is therefore

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

nature portfolio

8

9

www.nature.com/scientificreports/

$$
J _ {T} (\pmb {x}) = k _ {T, 1} \left\| \pmb {p} _ {\mathrm{err}} \right\| ^ {2} + k _ {T, 2} v _ {e r r} ^ {2} + k _ {T, 3} \dot {\psi} ^ {2} + (1 - c _ {l o c k}) k _ {T, 4} \left\| \pmb {q} _ {\mathrm{err}} \right\| ^ {2},\tag{23}
$$

where $k _ { T , i }$ are positive weights.

## Cost function: grasping

The grasping cost function takes the particularities of the UG into account; it guarantees that the gripper stays at a safe altitude from the ground as long as it is not located above the target, and it only allows the AM to descend while being in close vicinity. At the same time, if the UAV for some reason, e.g., a wind gust, gets dislocated from the target’s location, it is forced to climb again. For that reason, two constraint functions are defined. The altitude penalty constraint is defined as

$$
c _ {4} = 1 - \sigma \left(z, z _ {m i n}, k _ {s 4}, k _ {g 4}\right),\tag{24}
$$

where $z _ { m i n }$ marks the safe minimal altitude the AM has to keep. However, as this would prevent the AM from descending to the payload, an additional term is needed based on the xy-position relative to the target, i.e.,

$$
c _ {5} = 1 - \operatorname{pulse} \left(\left\| ^ {\mathbb {W}} \boldsymbol {p} _ {\text {ref[xy]}} - ^ {\mathbb {W}} \boldsymbol {p} _ {[ x y ]} \right\| ^ {2}, k _ {s 5}, k _ {g 5}\right),\tag{25}
$$

where $k _ { s }$ is chosen as a function of the radius r of the cone through which the UAV is funneled to the target. Herein $k_{s}(r = 0.1 m ) = 176.27$ was determined from solving the following equations:

$$
x _ {0, 5} (k _ {s}) := 1 - \text {pulse} \big (x, k _ {s}, k _ {g} = 1 \big) = 0. 5\tag{26a}
$$

$$
k _ {s} (r) := x _ {0, 5} (k _ {s}) = r ^ {2}.\tag{26b}
$$

The pulse function has the particularity of pulse $\left( x , k _ { s } , k _ { g } \right) = 0$ at $x = 0$ , resulting in no residual cost at $\begin{array} { r } { \mathbf { \nabla } _ { \pmb { p } } _ { \mathrm { r e f }   x y } = \mathbf { \nabla } _ { \pmb { p } } _ { x y } . } \end{array}$ . The total cost associated with the grasping constraints is thus defined as

$$
J _ {G} (\boldsymbol {x}) = k _ {G, 1} c _ {4} c _ {5} \left(1 + k _ {G, 2} (z _ {\min} - z) ^ {2}\right) + k _ {G, 3} (1 - c _ {5}) \left\| ^ {\mathbb {B}} \boldsymbol {\nu} \right\| ^ {2},\tag{27}
$$

where $k _ { G , i }$ are tuneable weights and $k _ { G , 3 } ( 1 - c _ { 5 } ) \big \| { } ^ { \mathbb { B } } \pmb { \nu } \big \| ^ { 2 }$ penalizes for any velocity close to the target.

## Cost function: repulsion

In many applications, it is useful to define areas that should be avoided during flight, $\mathbf { e . g . }$ , pedestrians, lamp posts, walls or cars. Herein, it is assumed that those areas can be approximated with one or multiple ellipsoids. It is assumed that the targets are static, localized, and cannot be overflown (for safety resp. physical reasons), thus resulting in a 2D xy-problem.

On that account, an axis-aligned ellipsis is defined, located at the world position $\left( o _ { x } , o _ { y } \right)$ with its minor and major axis defined by $\left( o _ { s x } , o _ { s y } \right)$ . A point $( p _ { x } , p _ { y } )$ is inside the ellipsis if

$$
\left| \frac {\left(p _ {x} - o _ {x}\right) ^ {2}}{\left(o _ {s x} / 2\right) ^ {2}} + \frac {\left(p _ {y} - o _ {y}\right) ^ {2}}{\left(o _ {s y} / 2\right) ^ {2}} <   1. \right|\tag{28}
$$

Reformulating that expression using the sigmoid logistic function yields

$$
c _ {R} = 1 - \sigma \left(\frac {\Delta p _ {x} ^ {2}}{\left(o _ {s x} / 2\right) ^ {2}} + \frac {\Delta p _ {y} ^ {2}}{\left(o _ {s y} / 2\right) ^ {2}}, 1, k _ {s 6}, k _ {g 6}\right).\tag{29}
$$

The repulsion cost function for a single area of repulsion i is thus

$$
J _ {R, i} = c _ {R, i} \cdot \sum \left(\binom{o _ {s x, i} ^ {2}}{o _ {s y, i} ^ {2}} - \binom{\Delta p _ {x, i} ^ {2}}{\Delta p _ {y, i} ^ {2}}\right),\tag{30}
$$

where a quadratic term was added to improve the gradient in the non-compliant region.

The total repulsion cost of all areas is, therefore

$$
J _ {R} (\boldsymbol {x}) = k _ {R} \sum_ {i} ^ {N _ {o}} J _ {R, i}.\tag{31}
$$

Herein (31) is included as a soft constraint, rather than as a hard constraint. This has the advantage of being computationally cheaper but may lead to collisions if the repulsion cost term is dominated by other cost functions.

An environment may contain hundreds of obstacles and including each obstacle in (5) makes solving the OCP computationally very expensive. However, there are generally only a handful of obstacles near the UAV that must be considered. Therefore by simply feeding the momentarily closest obstacles into the OCP’s parameter vector, a large environment with many obstacles can be considered with $N _ { o }$ still being reasonably small (here, $N _ { o } = 2 )$ Furthermore, the AM’s body size can be accounted for by simply expanding the ellipsis of the obstacle by the

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

natureportfolio

www.nature.com/scientificreports/

radius rB of the body, i.e., $\left( \hat { o } _ { s x } , \hat { o } _ { s y } \right) = \left( o _ { s x } + r _ { B } , o _ { s y } + r _ { B } \right)$ . Finally, an obstacle with a non-ellipsoidal shape can be approximated by placing several ellipses within its contour.

## Force control

For optimal operation, the UG requires the activation force to be controlled, i.e., kept constant, over the grasping interval. More precisely, the force should not exceed a certain level as it may cause damage to the gripper (or to the payload), and it must also not drop below a certain threshold as this servery degrades the grasping performance, as discussed in our previous work<sup>34</sup>.

The fundamental problem is thus to control the contact force, as it was shown in<sup>51</sup> and<sup>52</sup> for bridge inspection and $\mathrm { i n } ^ { 5 3 }$ in the context of aerial writing. The noticeable difference here is the strong nonlinearity of the elastic element and the shrinkage of the membrane, which consequently changes the stiffness of the system during operation and may also cause the complete loss of contact. The cascading force control approach followed herein is inspired $\mathrm { b y } ^ { 5 4 }$ , and55. Since the contact force measured by the load-cell and the position of the UAV are linked, the contact force tracking problem can be seen as a position tracking problem where the reference position is a function of the force tracking error. Motivated by this statement, the cascading control architecture as shown in Fig. 3 is developed.

## Problem formulation

The physical properties and grasping performance of the UG were rigorously analyzed in<sup>34</sup> with the main conclusion being that the system is highly non-linear and state-dependent. In particular, the stiffness of the elastic element changes from very soft to rigid-like.

The homologous model of the AM is as shown in Fig. 5 consisting of a mass-spring-damper system, where the stiffness k is non-linear, compression-only and dependant on the gripper’s state β and depth of entrance z. The unknown damping d contains various effects such as the friction between the filler particles and air resistance. The mass m is the total mass of the AM with u<sub>T</sub> being the cumulative thrust applied by the aircraft’s propulsion system.

The dynamics of the system are modeled according to the following set of equations

$$
\ddot {z} = \frac {1}{m} \bigl [ - f _ {k d} (z, \dot {z}) | _ {z > 0} + m g _ {0} - u _ {T} \bigr ],\tag{32a}
$$

$$
z (0) = 0,\tag{32b}
$$

$$
\dot {z} (0) = \nu_ {0}, \nu_ {0} > 0,\tag{32c}
$$

$$
f _ {k d} (z, \dot {z}) = f _ {k} (z) + f _ {d} (\dot {z}),\tag{32d}
$$

where $u _ { T }$ is the input (applied thrust) to the system, the states $\dot { z }$ and z are measurable, $f _ { d } ( z , \dot { z } )$ and $f _ { k } ( z )$ are smooth, positive definite functions. It is assumed that the system has an initial downward velocity $\dot { z } = \nu _ { 0 }$ . The initial position is defined as $z ( 0 ) = 0 ,$ which marks the position at which the gripper touches the ground. Assuming ground contact, the load-cell measures the contact force $f _ { m }$ at 100 Hz as

10

$$
f _ {m} = f _ {k d} (z, \nu_ {z}).\tag{33}
$$

![Image block](doc:477bc10/tier:standard/page:10/block:17)

Figure 5.   The UG in contact with the payload is modeled as a mass-spring-damper system, where the spring force is non-linear with respect to the penetration depth z and further depends on the UG state β. The contact force is measured by a load-cell between the UG’s membrane and the rest of the AM (represented by m). The damping d represents the friction of the grains in the filler as well as other effects such as air resistance.

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

nature portfolio

www.nature.com/scientificreports/

## Force tracking

The activation force is indirectly tracked by controlling the position (altitude) of the drone. The control solution thus consists of a force tracker that feeds into a robust sliding mode position tracker (Fig. 3) as explained in the following.

## Sliding mode position tracker

The position tracker has been realized with a classic sliding mode control (SMC) method<sup>56,57</sup>. The system can be seen as uni-axial (altitude only) since the UAV will be hovering (stationary in xy-direction, held in position mostly by friction) during the grasp. The non-linear uni-axial system is considered as

$$
\dot {v} _ {z} = f (\boldsymbol {x}) + g (\boldsymbol {x}) u (t) + \vartheta (t),\tag{34}
$$

where $f ( \cdot )$ and $g ( \cdot )$ are non-linear smooth functions and x being the state vector defined in (4). The unknown disturbance is assumed to be bounded $| \vartheta | < D$ . The sliding surface is defined as

$$
s = \dot {e _ {z}} - c e _ {z},\tag{35a}
$$

$$
\dot {s} = \ddot {e _ {z}} - c \dot {e _ {z}},\tag{35b}
$$

where $c > 0$ is a design parameter and $e _ { z } = z _ { r } - z$ is the tracking error. Assuming a constant rate reaching-law

$$
\dot {s} = - \eta \cdot \operatorname{sign} (s), \eta > 0,\tag{36}
$$

the input can be defined as

$$
u _ {T} = \frac {1}{g} \big (- \eta \cdot \mathrm{sign} (s) - \ddot {z} _ {r} + f + c \dot {e _ {z}} \big),\tag{37}
$$

which is stabilizes the system under the condition that $\eta > D ^ { 5 6 }$ . To reduce chatter, the sign function is replaced by the continuous saturation function<sup>56</sup>, as

$$
u _ {T} = \frac {1}{g} \big (- \eta \cdot \mathrm{sat} (s) - \ddot {z} _ {r} + f + c \dot {e _ {z}} \big).\tag{38}
$$

With the UAV in hover-position, the uni-axial dynamics can be stated as

$$
f _ {z} = \left\{ \begin{array}{l l} \dot {v} _ {z} & = f (\boldsymbol {x}) + g u (t) + \vartheta (t), \\ \dot {z} & = v _ {z}, \end{array} \right.\tag{39}
$$

with $\begin{array} { r } { f ( { \pmb x } ) = \frac { 1 } { m } \big ( f _ { m } - g _ { 0 } \big ) } \end{array}$ , and $\begin{array} { r } { g = \frac { 1 } { m } } \end{array}$ . Considering the sliding surface as defined in (35a) and the reaching law in (36), the control output uT of the tracker is defined as

$$
u _ {T} (t) = - f _ {m} + m \big (g _ {0} - c \dot {e} _ {z} - \eta \cdot \mathrm{sat} (s) \big).\tag{40}
$$

## Force tracker

The force applied by the UG to the payload, as it is measured by the sensor, is directly dependent on the system states z and ż. Therefore, the force can be regulated by commanding and tracking a specific position (altitude) $z _ { r } .$ To that goal, the force tracker is defined as

$$
z _ {r} = k _ {p} e _ {f} + w _ {e _ {f}},\tag{41a}
$$

$$
\dot {w} _ {e f} = k _ {i} e _ {f},\tag{41b}
$$

where $k _ { p }$ and $k _ { i }$ are positive design variables. The gripper is closed once the system has reached steady-state, $\mathbf { i . e . , }$ $| e _ { f } | < c _ { e 1 } ^ { \star }$ and $| \dot { e } _ { f } | < c _ { e 2 }$ with $c _ { e 1 } , c _ { e 2 }$ being small positive values. Closing the gripper triggers its state transition from soft to rigid. The complete control architecture is depicted in Fig. 3. The simulated system response for the closed-loop system with an initial position $z ( 0 ) = 0   \mathrm { m }$ and velocity of $\dot { z } ( 0 ) = 0 . 1   \mathrm { m s } ^ { - 1 }$ is shown in Fig. 6. The design variables were experimentally chosen as stated in Table 2.

**Remark 2** Herein z is also synonymous to the UAV’s altitude relative to the position the gripper first entered in contact with the payload, i.e., the point where $f _ { m } > \delta$ and $\dot { f } _ { m } > 0$ is measured (δ being a small threshold value).

| Equation | Tuneable constants | Assigned values |
| --- | --- | --- |
| SMC (40) | (c,η,ǫ) | (3,4,0.8) |
| Force Tracker (41) | k<sub>p</sub>,k<sub>i</sub> | (0.03,0.05) |

Table 2.   The empirically tuned constants of the SMC.

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

nature portfolio

11

www.nature.com/scientificreports/

![Chart block](doc:477bc10/tier:standard/page:12/block:2)

![Chart block](doc:477bc10/tier:standard/page:12/block:3)

![Chart block](doc:477bc10/tier:standard/page:12/block:4)

![Chart block](doc:477bc10/tier:standard/page:12/block:5)

Figure 6.   Simulated closed-loop response of the force controller. The gripper is closed once the system reaches steady-state (around the 4 s mark). The chattering on the input u(t) is effectively mitigated by the saturation function.

By definition, the initial position $z ( 0 )$ is thus zero. An initial velocity $\dot { z } ( 0 ) > 0$ is required for the AM to engage with the payload (commanded by the MPC).

The gripper controller sends the close command around the $t = 4$ s mark as the closed system reaches steadystate. This triggers the UG’s state transition from soft to rigid during which the membrane shrinks, and consequently, the UAV has to descend to compensate for the diminishing contact force.

## Numerical validation and virtual experiment

## Numerical validation

The objective of this section is to verify that the developed cost functions produce the desired outcomes and behaviors. To that aim the developed cost functions are included in (8) as the sum of the individual cost functions for perception (18), position tracking (23), grasping (27), repulsion (31), and an additional term $J _ { U }$ that penalizes for energy-inefficient trajectories:

$$
J (\boldsymbol {x}, \boldsymbol {u}) = J _ {P} (\boldsymbol {x}) + J _ {T} (\boldsymbol {x}) + J _ {G} (\boldsymbol {x}) + J _ {R} (\boldsymbol {x}) + J _ {U} (\boldsymbol {u}).\tag{42}
$$

The quadratic control effort penalty is defined as

$$
J _ {U} (\boldsymbol {u}) = \boldsymbol {u} ^ {T} \boldsymbol {Q} _ {u} \boldsymbol {u}.\tag{43}
$$

A potential issue can arise as a consequence of using soft constraints on the objectives (18), (27) and (31) where any non-bounded cost in (42) can dominate all other objectives, which, ultimately, leads to a violation of the soft constraints (in particular the repulsion constraint). Herein, the position tracking cost (23) represents such a non-bounded cost. Therefore, our implementation includes a carrot-chasing law for position tracking that feeds a virtual target location $\mathtt { W } _ { \pmb { \mathscr { P } } _ { \mathtt { r e f } , \mathtt { v i r t } } }$ to the MPC that cannot exceed a certain distance from the UAV’s current position. This effectively means that (23) is bounded, regardless of the actual distance to the target. The virtual target displacement w is defined as follows

$$
\boldsymbol {w} = ^ {\mathrm{W}} \boldsymbol {p} _ {\text {ref,virt}} - ^ {\mathrm{W}} \boldsymbol {p},\tag{44a}
$$

$$
\| \boldsymbol {w} \| \leq w _ {m a x},\tag{44b}
$$

$$
w _ {m a x} = N \cdot t _ {s} \cdot v _ {m a x}.\tag{44c}
$$

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

natureportfolio

12

www.nature.com/scientificreports/

where $w _ { m a x }$ represents the maximum distance that can be covered during the moving horizon at speed $\nu _ { m a x } , N$ is the number of stages in the horizon, and $t _ { s }$ is the time step. The virtual target point $\mathtt { W _ { \mathtt { \hat { P } } _ { \mathtt { r e f } , \mathtt { v i r t } } } } ^ { \mathtt { \hat { P } } }$ is fed to the MPC as $\mathtt { `` \pmb { p } _ { r e f } = \mathtt { `` \pmb { p } _ { r e f } } , \mathtt { v i r t } }$ with the reference velocities $\nu _ { 0 } ,$ and vN defined as follows

$$
\nu_ {0} = \alpha \cdot \nu_ {m a x},\tag{45}
$$

$$
v _ {N} = \left\{ \begin{array}{l l} 0 & \text {if} \| \boldsymbol {w} \| <   w _ {\max}, \\ v _ {\max} & \text {otherwise}, \end{array} \right.\tag{46}
$$

$$
\alpha = \| \boldsymbol {w} \| / w _ {\max} \in [ 0; 1 ].\tag{47}
$$

The UAV is thus encouraged to travel at maximum speed if the virtual target is located at a distance $\| \pmb { w } \| \geq w _ { m a x } ,$ i.e., the target cannot be reached within the horizon. Once the target gets closer $( \| \pmb { w } \| < w _ { m a x } )$ , the UAV has to slow down and is incentivized to reach zero velocity at the end of the moving horizon. The initial reference velocity v<sub>0</sub> is gradually reduced as the robot gets closer to the target point.

The developed MPC is validated numerically in three different scenarios, testing the perception, tracking, grasping, and obstacle avoidance components. The implementation uses the Optimal Control Problem (OCP) described in (8) within the $\mathrm { O p E n ^ { 5 8 } }$ framework that also manages code generation and auto-differentiation using $\mathrm { C a s A D i ^ { 5 9 } }$ , and it employs the fast PANOC solver for embedded applications.

As indicated $\mathrm { i n ^ { 6 0 } }$ , the prediction horizon must be chosen carefully such that a change to the input u has a chance to realize an effect on the system states. Herein, the duration of the moving horizon is therefore based on the slowest subsystem of (6), which has the time constant $\tau = 0 . 5 4   \mathrm { s }$ (see Table 1). Since a first order system reaches steady-state after 5τ, and given an adequate sampling interval of $T _ { s } = 0 . 1   \mathrm { s }$ , the number of stages can be calculated as

$$
N = \frac {5 \tau}{T _ {s}} = 2 6.\tag{48}
$$

The simulation performed inside MATLAB applies the first set of inputs from the MPC to the model defined in (6) and updates the system states using the forward Euler integration scheme. The empirically tuned weights of the MPC used throughout the simulated scenarios are as indicated in Table 3.

## Scenario 1 (perception, inside FoV)

In this scenario, the UAV starts with its initial state set to $( 2    m , - 2    m , 1    m , 2 2 5 ^ { \circ } )$ and with the visual target located at $( 0 , 0 , 0 ) \mathrm { m }$ . The commanded trajectory is a circle in xy-plane centered around the origin with a radius of 2 m. The robot starts with the visual target in view, but due to the circular trajectory, it has to continuously adjust its heading to keep up with the target. The soft constraint concerning the vertical location of the target in the virtual image plane allows the UAV to keep the commanded altitude even though the target is not at the center of the frame. Furthermore, an obstacle was added defined as $\pmb { o } _ { 1 } = ( 0 , 2 , 2 , 1 )$ m. Due to its repulsion zone, the robot leaves its circular reference trajectory to avoid the obstacle. The 3D trajectory taken by the robot and the corresponding graphs are shown in Fig. 7.

## Scenario 2 (perception, outside FoV)

This scenario is identical to scenario 1, except that the UAV starts with the camera pointing away from the target, i.e., with starting position $( 2    m , - 2    m , 1    m , 4 5 ^ { \circ } )$ , which represents a worst-case-scenario. Without the bias term in the perception cost, the optimization problem tends to converge in the sense that the camera keeps pointing away from the visual target. But with the formulation in (18), as shown in Fig. 8, the robot does manage to orient itself correctly to the target.

## Scenario 3 (grasping approach)

In this scenario, the UAV starts with its initial state set to $( 2    m , 0    m , 2    m , - 90^{\circ} )$ and has the positional and visual target set to $( - 1 . 5   \mathrm { m } , 0   \mathrm { m } , 0   \mathrm { m } , 4 5 ^ { \circ } )$ . Since the target is in the FoV, the MPC ignores the desired orientation and instead assures that the target stays in the FoV. A safety distance of 0.5 m was defined, which keeps the robot at a safe distance from the ground and only allows it to descend when close to the target (in xy-plane). At the same time, the perception constraint is dropped close to the target to avoid over-constraining the problem. The scenario is successfully executed as depicted in Fig. 9.

| Cost function | Tuneable constants | Assigned values |
| --- | --- | --- |
| Perception (18) | k<sub>s1</sub>,k<sub>g1</sub>,k<sub>s2</sub>,k<sub>g2</sub>,k<sub>s3</sub>,k<sub>g3</sub> | (1,5,0,30,1,20) |
| Tracking (23) | k<sub>T</sub>,1,k<sub>T</sub>,2,k<sub>T</sub>,3,k<sub>T</sub>,4 | (10,20,10,100) |
| Grasping (27) | k<sub>G</sub>,1,k<sub>G</sub>,2,k<sub>G</sub>,3,k<sub>s4</sub>,k<sub>g4</sub>,k<sub>s5</sub>,k<sub>g5</sub> | (50,1,80,20,1,0,176.2747) |
| Obstacle (31) | k<sub>R</sub>,k<sub>s6</sub>,k<sub>g6</sub> | (1,1,20) |
| Control effort (43) | Q<sub>u</sub> | (10,10,10,10) |

Table 3.   The empirically tuned gains of the MPC.

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

nature portfolio

13

www.nature.com/scientificreports/

![Chart block](doc:477bc10/tier:standard/page:14/block:2)

![Chart block](doc:477bc10/tier:standard/page:14/block:3)

![Chart block](doc:477bc10/tier:standard/page:14/block:4)

![Chart block](doc:477bc10/tier:standard/page:14/block:5)

![Chart block](doc:477bc10/tier:standard/page:14/block:6)

Figure 7.   Scenario 1: The UAV starts with the visual target in the FoV of the camera. A circular trajectory is commanded to the UAV, which in turn keeps the visual target in the FoV and simultaneously avoids collision with the obstacle placed in the path. The +x direction of the drone is represented by the red segment and the +z direction of the camera is shown with a green arrow.

## Virtual experiment

## Object detection pipeline

Visual servoing is an essential part of autonomous grasping as it guides the AM towards the payload using sensor feedback. By doing so, it relies heavily on the information provided by the visual sensors (e.g., cameras) as well as the processing chain used to extract various pieces of information such as position, orientation, size, or material.

For this application, the simulated UAV is equipped with the stereo depth camera RealSense D435 that provides an RGB image with an associated depth channel (see Fig. 4). Blob detection is applied to the RGB image to detect objects based on their color and size. Using a pinhole camera model, the centroid of the detected blob is deprojected to a 3D point with the help of the depth information. Note that since the orientation of the payload is not required for the UG to operate, the vision pipeline can be kept lean and efficient, ideal for low-power embedded hardware.

## Autonomous grasping in simulation

In this section, the components developed throughout this work are applied in a model scenario that has the disposal of a grasping object as its goal. The scenario is set up in Gazebo, a robotics simulator that performs a realistic simulation of the flight dynamics and sensors as well as the autopilot of a UAV inside a virtual environment.

The AM used throughout this work is depicted in Fig. 10a and consists of a hexacopter carrying the simulated UG as developed in the subsection on UAV modeling. It also features a stereo-vision camera that is used to localize the payload. A modified PX4<sup>61</sup> serves as the autopilot for the drone and assumes communication with the UG via a custom interface module. The custom module further exposes the state information of the gripper to the outside world via MAVLink<sup>62</sup> and consequently to ROS<sup>63</sup> via a custom MAVROS plugin. Furthermore, the commands from ROS are forwarded to the gripper, making it fully integrated into the ROS ecosystem despite being directly connected to the Pixhawk autopilot.

The complete, system architecture is as depicted in Fig. 3. The mission planner pulls in all relevant information from ROS and provides the autopilot and gripper with the relevant commands based on the state of the mission. The intention is that the operator provides a rough description of the scenario (environment, obstacles, location of the payload), and then, based on that, the mission planner coordinates all the components to ensure the successful execution of the mission. The payload’s initial position can be a rough estimate as it gets updated automatically once it enters the FoV of the camera. In addition to the mission planner, a computer vision ROS node handles the object detection based on the color and shape (blob detection) and depth images and exposes the detected 3D coordinates of the payload to the mission planner.

To stay within the scope of this paper, the MPC is made aware of potential obstacles by manually specifying their bounds before launching the simulation. For real applications, online visual SLAM can be used to create a map of the environment in real-time, e.g.,<sup>64</sup> and consequently generating and feeding a list of obstacles to the MPC. As mentioned in the cost function on tracking, the list of obstacles is sorted by their distance to the UAV (shortest distance to ellipsoid), and only the closest $\bar { N } _ { o }$ obstacles are fed into the MPC’s parameter vector (5).

## Pick and place scenario

A grasping object has been identified in a parking garage close to a car. The goal of this simulation is to pick up the approximately localized object (±0.5 m) and transport it to a dropoff site. The AM uses its onboard camera to further refine the localization of the object during the approach. The MPC handles the trajectory generation

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

natureportfolio

14

www.nature.com/scientificreports/

![Chart block](doc:477bc10/tier:standard/page:15/block:2)

![Chart block](doc:477bc10/tier:standard/page:15/block:3)

![Chart block](doc:477bc10/tier:standard/page:15/block:4)

![Chart block](doc:477bc10/tier:standard/page:15/block:5)

![Chart block](doc:477bc10/tier:standard/page:15/block:6)

Figure 8.   Scenario 2: The UAV starts with the visual target outside of the FoV of the camera and consequently has to perform almost a $1 8 0 ^ { \circ }$ turn to regain vision on the target, which represents a worst-case scenario to the optimizer.

![Chart block](doc:477bc10/tier:standard/page:15/block:8)

![Chart block](doc:477bc10/tier:standard/page:15/block:9)

![Chart block](doc:477bc10/tier:standard/page:15/block:10)

![Chart block](doc:477bc10/tier:standard/page:15/block:11)

![Chart block](doc:477bc10/tier:standard/page:15/block:12)

Figure 9.   Scenario 3: The UAV approaches the target as if it would pick it up. It is not allowed to drop below 1 m until it is relatively close to the target in xy-plane and only then is the constraint lifted. At the same time, the perception constraint is faded out such that it does not over-constrain the problem.

throughout the simulation and thus guides the UAV to the object respecting the FoV of the camera and vertical descent imposed by the gripper, while avoiding any obstacles such as the pillars, walls, and cars in the parking garage. Having reached the object, the control scheme is changed to force control via ζ, where a nominal activation force of 2 N is tracked. After reaching steady-state on the exerted force, the simulated UG is closed, and the object is grasped successfully. The MPC now takes the AM to the dropoff site where the object is released. Finally, the AM returns to its starting position, where it lands again on the UG. The scenario is visualized in Fig. 10b.

## Results

The path taken by the UAV is visualized in Fig. 10c alongside the obstacles known to the MPC. The xy-position and altitude are plotted separately in Fig. 13. The UAV successfully avoids all obstacles on its way and graciously approaches the target such that it can be grasped by the gripper. The robot then moves to the dropoff area, again avoiding all obstacles along its path. The MPC commands velocities (x, y, z, and yaw) at 100 Hz that are tracked via a set of cascading PID controllers for the roll, pitch, and yaw axis, resp., the velocities in x and y. The aforementioned SMC tracks the commanded velocity in z. The commanded and actual velocities are visualized in Fig. 13. It can be seen that the commanded velocity in z-direction approaches a very gentle − 0.06 ms<sup>−1</sup>, which

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

natureportfolio

15

www.nature.com/scientificreports/

![Image block](doc:477bc10/tier:standard/page:16/block:2)

![Image block](doc:477bc10/tier:standard/page:16/block:3)

(a)

![Image block](doc:477bc10/tier:standard/page:16/block:5)

(b)

![Image block](doc:477bc10/tier:standard/page:16/block:7)

(c)

Figure 10.   Virtual experiment; (a) The AM setup inside the Gazebo simulation consists of a hexacopter carrying the simulated UG and a stereo-vision camera (RealSense D435) for the localization of the payload in three dimensions; (b) The parking lot scenario in Gazebo. The payload was identified between the pickup truck and a pillar in a parking lot. The drone equipped with the UG is located at the starting position ’S’. It enters the parking via the entrance avoiding the walls and pillars. After establishing a successful grasp, the AM then transports the cylindrical object to the dropoff site; (c) The obstacles (walls, pillars, cars) are modeled as ellipses. The path taken by the UAV is traced in teal, and the path taken by the object is shown in green. The object is picked up and placed inside in the dropoff area ’D’ before the UAV returns and lands at the location ’S’.

![Chart block](doc:477bc10/tier:standard/page:16/block:10)

Figure 11.   The MPC commands velocities in x, y, z, and yaw directions, which are tracked by the low-level controllers, including the SMC for altitude. The payload enters the field of view of the camera at the 30 s mark, where the MPC takes corrective actions such that the payload stays in view. The UAV carefully approaches the payload at the 37 s mark and departs towards the drop zone at the end of the grasping phase. After dropping the payload, the UAV lands back on the gripper at the start location.

allows for a relatively smooth transition to the force-control scheme which is shown in detail in Fig. 12 between the 35 s and 43 s mark. A nominal force of 2 N is tracked by the SMC during the grasping interval. Once the activation force reaches steady-state, the gripper is closed at the 37 s mark. After having acquired a secure grasp, the UAV takes off (Fig. 13, 43 s mark). Consequently, the gripper’s load cell registers the weight of the payload (200 g), which is fed back to the SMC, which is thus aware of the changed mass of the system. A comprehensive video detailing the entire experiment, showcasing the UAV’s path, obstacle avoidance, approach to the object, and the grasping process, is available for a more nuanced understanding and visualization of the results (see Movie S1 in the Supplementary Materials for details).

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

natureportfolio

16

www.nature.com/scientificreports/

![Chart block](doc:477bc10/tier:standard/page:17/block:2)

Figure 12.   A nominal force of 2 N is tracked during the contact period between 35 s and 43 s. The gripper is closed after reaching steady-state at t = 37 s. After takeoff, the force sensor is used to get an estimate for the weight of the payload, here 200 g, resp. − 1.95 N. At the 78 s mark, the payload is dropped in the drop-off area. The state variable $\beta 1$ represents the internal state of the gripper (1 for fluidized, 0 for stiff).

![Chart block](doc:477bc10/tier:standard/page:17/block:4)

![Chart block](doc:477bc10/tier:standard/page:17/block:5)

Figure 13.   The xy-position and yaw angle (top) and the altitude (bottom). The visual constraints lead to the altitude to first rise before sharply decreasing as the UAV comes very close to the payload and the visual constraint is phased out. Likewise, a small adjustment in yaw can be observed at that point (29 s mark).

## Discussion

The primary findings of this study underscore the positive synergetic effects between mechanical intelligence, and state-of-the-art control techniques for AMs. Thanks to the passive intelligence built into the mechanics of the UG, the control system of the AM can be kept relatively straightforward, which is a net benefit over existing solutions that often require complicated and expensive algorithms to find the payload’s orientation to calculate the optimal angle of approach.

Leveraging the principles of granular jamming, the UG showcased adeptness in handling various objects, irrespective of their geometrical intricacies<sup>34</sup>. The trajectory optimization, when coupled with trajectory tracking, furnishes the UAV with the capability to achieve optimal flight paths in real-time. This combination of realtime trajectory optimization and force control paves the way for increased autonomy, enabling AMs to operate efficiently without constant human intervention.

The current research landscape, while burgeoning with innovations, often leans towards compensating shortcomings, e.g., pin-point accuracy requirements, by enhancing the UAV’s agility and precision. Although a viable approach, it adds substantial complexity and costs and is diametrically different from our proposed solution which shifts the complexity back to the mechanical system of the gripper where it is handled using the passive intelligence baked into the jamming membrane. Our approach offers an integrated solution that synergizes the strength of both the mechanical system as well as the control system to address the multifaceted challenges of aerial grasping.

This research shows promising avenues for a broad spectrum of sectors. With advancements in aerial grasping capabilities, industries demanding precise material handling in remote or elevated locations, such as construction

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

natureportfolio

17

www.nature.com/scientificreports/

or agriculture, stand to benefit immensely. The potential of the research is particularly striking in scenarios like disaster response, where the urgency to operate efficiently in challenging terrains is paramount. Moreover, the findings could catalyze a more extensive deployment of UAVs in diverse areas, including environmental monitoring and urban delivery tasks. On the design front, the insights from this study could guide the evolution of future UAV designs, optimizing them for more general aerial grasping tasks.

The UG’s design mainly favors grasping objects from the floor, which challenges alternate orientations like horizontal grasping as the granular material would accumulate unevenly around the object. Although this allows for simple grasping strategies, it does limit the use of the AM to cases with enough space for the drone’s body not to collide with the surroundings. We believe this issue can in part be addressed with design changes to the membrane and also on the control side, inspiration can be taken from various research articles dealing with building inspection requiring physical contact<sup>65</sup>.

## Conclusion

In our previous work, we developed a universal jamming gripper for UAVs, showing its grasping capabilities in real experiments. Although the grasping procedure requires neither precise positioning nor contact force control (major advantages of our design), the requirement for an operator in the loop was still detrimental to its reliability as controlling several parameters simultaneously quickly overburdened the pilots. This study thus marks the first step towards automated aerial grasping with UGs by taking the human out of the loop. Based on the experimental results of our previous work, a simulation model of a UG was developed upon which an adequate control strategy was built, consisting of a force tracker and an optimizing constraint trajectory generator. The control strategy was validated using numerical simulations and virtual experiments.

Future work consists of deploying and testing the developed solution on real hardware. Furthermore, the current blob detection-based vision pipeline is too simplistic to cope with real-world objects and we believe the system could benefit from modern learning-based methods. This could also enable the AM to detect suitable landing locations and thus capitalize on the AM’s ability to land or rest directly on the gripper also in unconventional places, e.g., on branches or posts. Prop wash is still likely to dislocate lightweight objects on approach although the trajectory taken by the AM reduces its effects. A solution to this could entice further mechanical changes to the AM, e.g., increasing the distance between the gripper and the UAV, or adding some form of shielding against the airflow. Moreover, global trajectory planning (pathfinding) is currently missing from our solution, limiting the AM’s operation space. Lastly, the AM could be a good candidate to include in a multi-robot cooperative aerial manipulation scheme for larger and heavier payloads, exploiting recent developments in inter-robot management schemes<sup>66</sup> and combining those with the simplicity and unique abilities of our grasping solution.

## Data availibility

The datasets used and/or analyzed during the current study are available from the corresponding author on reasonable request.

Received: 17 November 2023; Accepted: 16 May 2024

Published online: 25 May 2024

## References

1. Liu, H. et al. Improved GBS-YOLOv5 algorithm based on YOLOv5 applied to UAV intelligent traffic. Sci. Rep. 13, 9577 (2023).

2. Chen, N. et al. A self-rotating, single-actuated UAV with extended sensor field of view for autonomous navigation. Sci. Robot. 8, eade4538 (2023).

3. Song, Y., Romero, A., Müller, M., Koltun, V. & Scaramuzza, D. Reaching the limit in autonomous racing: Optimal control versus reinforcement learning. Sci. Robot. 8, eadg1462 (2023).

4. Kaufmann, E. et al. Champion-level drone racing using deep reinforcement learning. Nature 620, 982–987 (2023).

5. Kopfstedt, T., Mukai, M., Fujita, M. & Ament, C. Control of formations of UAVs for surveillance and reconnaissance missions. IFAC Proc. Vol. 41, 5161–5166 (2008).

6. Li, X. & Savkin, A. V. Networked unmanned aerial vehicles for surveillance and monitoring: A survey. Future Internet 13, 174 (2021).

7. Casbeer, D. W., Kingston, D. B., Beard, R. W. & McLain, T. W. Cooperative forest fire surveillance using a team of small unmanned air vehicles. Int. J. Syst. Sci. 37, 351–360 (2006).

8. Freimuth, H. & König, M. Planning and executing construction inspections with unmanned aerial vehicles. Autom. Constr. 96, 540–553 (2018).

9. Debus, P. & Rodehorst, V. Multi-scale flight path planning for UAS building inspection. In Proceedings of the 18th International Conference on Computing in Civil and Building Engineering: ICCCBE 2020, 1069–1085 (Springer, 2021).

10. Mohan, M. et al. UAV-supported forest regeneration: Current trends, challenges and implications. Remote Sens. 13, 2596 (2021).

11. Nordin, Z. & Salleh, A. M. Application of unmanned aerial vehicle (UAV) in terrain mapping: Systematic literature review. Int. J. Sustain. Constr. Eng. Technol. 13, 216–223 (2022).

12. Zhang, Z., Liu, X. & Feng, B. Research on obstacle avoidance path planning of UAV in complex environments based on improved Bézier curve. Sci. Rep. 13, 16453 (2023).

13. Fang, Y., Yao, Y., Zhu, F. & Chen, K. Piecewise-potential-field-based path planning method for fixed-wing UAV formation. Sci. Rep. 13, 2234 (2023).

14. Bonyan Khamseh, H., Janabi-Sharifi, F. & Abdessameud, A. Aerial manipulation—A literature survey. Robot. Auton. Syst. 107, 221–235 (2018).

15. Ruggiero, F., Lippiello, V. & Ollero, A. Aerial manipulation: A literature review. IEEE Robot. Autom. Lett. 3, 1957–1964 (2018).

16. Ladig, R., Paul, H., Miyazaki, R. & Shimonomura, K. Aerial manipulation using multirotor UAV: a review from the aspect of operating space and force. J. Robot. Mechatron. 33, 196–204 (2021).

17. Kruse, L. & Bradley, J. A Hybrid, actively compliant manipulator/gripper for aerial manipulation with a multicopter. In 2018 IEEE International Symposium on Safety, Security, and Rescue Robotics (SSRR), 1–8 (IEEE, 2018).

18. Popek, K. M. et al. Autonomous grasping robotic aerial system for perching (AGRASP). In 2018 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), 1–9 (IEEE, 2018).

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

natureportfolio

18

www.nature.com/scientificreports/

19. Hang, K. et al. Perching and resting-A paradigm for UAV maneuvering with modularized landing gears. Sci. Robot. 4, eaau6637 (2019).

20. Meng, J., Buzzatto, J., Liu, Y. & Liarokapis, M. On aerial robots with grasping and perching capabilities: A comprehensive review. Front. Robot. AI 8, 739173 (2022).

21. Zhao, M., Okada, K. & Inaba, M. Versatile articulated aerial robot DRAGON: Aerial manipulation and grasping by vectorable thrust control. Int. J. Robot. Res. 42, 214–248 (2023).

22. Bauer, E., Cangan, B. G. & Katzschmann, R. K. Autonomous Vision-based Rapid Aerial Grasping. arXiv preprint [arXiv:2211.13093](http://arxiv.org/abs/2211.13093) (2022).

23. Ryll, M. & Katzschmann, R. K. SMORS: A soft multirotor UAV for multimodal locomotion and robust interaction. In 2022 International Conference on Robotics and Automation (ICRA), 2010–2016 (IEEE, 2022).

24. Appius, A. X. et al. Raptor: Rapid aerial pickup and transport of objects by robots. In 2022 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), 349–355 (IEEE, 2022).

25. Fishman, J., Ubellacker, S., Hughes, N. & Carlone, L. Dynamic Grasping with a“ Soft” Drone: From Theory to Practice. In 2021 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), 4214–4221 (IEEE, 2021).

26. Zhang, Y., Zhang, W., Gao, P., Zhong, X. & Pu, W. Finger-palm synergistic soft gripper for dynamic capture via energy harvesting and dissipation. Nat. Commun. 13, 7700 (2022).

27. Nguyen, P. H. & Kovač, M. Adopting physical artificial intelligence in soft aerial robots. In IOP Conference Series: Materials Science and Engineering, Vol. 1261, 012006 (IOP Publishing, 2022).

28. Zheng, P., Xiao, F., Nguyen, P. H., Farinha, A. & Kovac, M. Metamorphic aerial robot capable of mid-air shape morphing for rapid perching. Sci. Rep. 13, 1297 (2023).

29. Brown, E. et al. Universal robotic gripper based on the jamming of granular material. Proc. Natl. Acad. Sci. 107, 18809–18814 (2010).

30. Howard, D. et al. A Comprehensive Dataset of Grains for Granular Jamming in Soft Robotics: Grip Strength and Shock Absorption. arXiv preprint (2022). [arXiv:2212.06511](http://arxiv.org/abs/2212.06511).

31. Amend, J. R., Brown, E., Rodenberg, N., Jaeger, H. M. & Lipson, H. A positive pressure universal gripper based on the jamming of granular material. IEEE Trans. Robot. 28, 341–350 (2012).

32. Shintake, J., Cacucciolo, V., Floreano, D. & Shea, H. Soft robotic grippers. Adv. Mater. 30, 1707035 (2018).

33. D’Avella, S., Tripicchio, P. & Avizzano, C. A. A study on picking objects in cluttered environments: exploiting depth features for a custom low-cost universal jamming gripper. Robot. Comput. Integr. Manuf. 63, 101888 (2020).

34. Kremer, P., Rahimi Nohooji, H., Sanchez-Lopez, J. L. & Voos, H. TRIGGER: A lightweight universal jamming gripper for aerial grasping. IEEE Access 11, 50098–50115 (2023).

35. Wu, C., Liu, H., Lin, S., Li, Y. & Chen, Y. Investigation of fluidic universal gripper for delicate object manipulation. Biomimetics 8, 209 (2023).

36. Quan, L., Han, L., Zhou, B., Shen, S. & Gao, F. Survey of UAV motion planning. IET Cyber-Syst. Robot. 2, 14–21. [https://doi.org/10.1049/iet-csr.2020.0004](https://doi.org/10.1049/iet-csr.2020.0004) (2020).

37. Jones, M., Djahel, S. & Welsh, K. Path-planning for unmanned aerial vehicles with environment complexity considerations: A survey. ACM Comput. Surv. 55, 1–39. [https://doi.org/10.1145/3570723](https://doi.org/10.1145/3570723) (2023).

38. Ding, X., Guo, P., Xu, K. & Yu, Y. A review of aerial manipulation of small-scale rotorcraft unmanned robotic systems. Chin. J. Aeronaut. 32, 200–214. [https://doi.org/10.1016/j.cja.2018.05.012](https://doi.org/10.1016/j.cja.2018.05.012) (2019).

39. Penin, B., Spica, R., Giordano, P. R. & Chaumette, F. Vision-based minimum-time trajectory generation for a quadrotor UAV. In 2017 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), Vol. 2017-Septe, 6199–6206, [https://doi.org/10.1109/IROS.2017.8206522](https://doi.org/10.1109/IROS.2017.8206522) (IEEE, 2017).

40. Liu, S., Wang, Z., Sheng, X. & Dong, W. Hitchhiker: A quadrotor aggressively perching on a moving inclined surface using compliant suction cup gripper. IEEE Trans. Autom. Sci. Eng.[https://doi.org/10.1109/TASE.2023.3263558](https://doi.org/10.1109/TASE.2023.3263558) (2024).

41. Chen, H., Quan, F., Fang, L. & Zhang, S. Aerial grasping with a lightweight manipulator based on multi-objective optimization and visual compensation. Sensors 19, 4253. [https://doi.org/10.3390/s19194253](https://doi.org/10.3390/s19194253) (2019).

42. Jayaweera, H. M. & Hanoun, S. A dynamic artificial potential field (D-APF) UAV path planning technique for following ground moving targets. IEEE Access 8, 192760–192776. [https://doi.org/10.1109/ACCESS.2020.3032929](https://doi.org/10.1109/ACCESS.2020.3032929) (2020).

43. Seo, H., Kim, S. & Kim, H. J. Aerial grasping of cylindrical object using visual servoing based on stochastic model predictive control. In 2017 IEEE international conference on robotics and automation (ICRA), 6362–6368, [https://doi.org/10.1109/ICRA.2017.7989751](https://doi.org/10.1109/ICRA.2017.7989751) (IEEE, 2017).

44. Lee, H., Kim, H. & Kim, H. J. Planning and control for collision-free cooperative aerial transportation. IEEE Trans. Autom. Sci. Eng. 15, 189–201. [https://doi.org/10.1109/TASE.2016.2605707](https://doi.org/10.1109/TASE.2016.2605707) (2018).

45. Romero, A., Sun, S., Foehn, P. & Scaramuzza, D. Model predictive contouring control for time-optimal quadrotor flight. IEEE Trans. Robot. 38, 3340–3356. [https://doi.org/10.1109/TRO.2022.3173711](https://doi.org/10.1109/TRO.2022.3173711) (2022).

46. Liufu, Y., Jin, L., Shang, M., Wang, X. & Wang, F.-Y. ACP-incorporated perturbation-resistant neural dynamics controller for autonomous vehicles. IEEE Trans. Intell. Veh.[https://doi.org/10.1109/TIV.2023.3348632](https://doi.org/10.1109/TIV.2023.3348632) (2024).

47. Sathya, A. et al. Embedded nonlinear model predictive control for obstacle avoidance using PANOC. In 2018 European Control Conference, ECC 2018 1523–1528, [https://doi.org/10.23919/ECC.2018.8550253](https://doi.org/10.23919/ECC.2018.8550253) (2018). [arXiv:1904.10546](http://arxiv.org/abs/1904.10546).

48. Zhu, H., Yang, J., Zhang, Y., Feng, X. & Ma, Z. Nonlinear dynamic model of air spring with a damper for vehicle ride comfort. Nonlinear Dyn. 89, 1545–1568 (2017).

49. Stella, L., Themelis, A., Sopasakis, P. & Patrinos, P. A simple and efficient algorithm for nonlinear model predictive control. In 2017 IEEE 56th Annual Conference on Decision and Control (CDC), Vol. 2018-Janua, 1939–1944 (IEEE, 2017).

50. Falanga, D., Foehn, P., Lu, P. & Scaramuzza, D. PAMPC: Perception-aware model predictive control for quadrotors. In 2018 IEEE/ RSJ International Conference on Intelligent Robots and Systems (IROS), 1–8, [https://doi.org/10.1109/IROS.2018.8593739](https://doi.org/10.1109/IROS.2018.8593739) (IEEE, 2018). [arXiv:1804.04811](http://arxiv.org/abs/1804.04811).

51. Ikeda, T. et al. Wall contact by octo-rotor UAV with one DoF manipulator for bridge inspection. In 2017 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), Vol. 2017-Septe, 5122–5127 (IEEE, 2017).

52. Ikeda, T. et al. Stable impact and contact force control by UAV for inspection of floor slab of bridge. Adv. Robot. 32, 1061–1076 (2018).

53. Tzoumanikas, D. et al. Aerial manipulation using hybrid force and position NMPC applied to aerial writing. In Robotics: Science and Systems XVI (Robotics: Science and Systems Foundation, 2020).

54. Chen, Y. P. & Chang, J. L. Sliding-mode force control of manipulators. Proc. Natl. Sci. Counc. Repub. China Part A Phys. Sci. Eng. 23, 281–288 (1999).

55. Luo, H., Hu, R. & Deng, H. Force control of an underactuated prosthetic hand based on sliding mode with exponential reaching law. In Proceedings of the 2016 International Conference on Advanced Electronic Science and Technology (AEST 2016), Aest, 186–192 (Atlantis Press, Paris, France, 2016).

56. Edwards, C. & Spurgeon, S. Sliding Mode Control: Theory and Applications (Crc Press, Boca Raton, 1998).

57. Liu, J. Sliding Mode Control Using MATLAB (Academic Press, Cambridge, 2017).

58. Sopasakis, P., Fresk, E. & Patrinos, P. OpEn: Code generation for embedded nonconvex optimization. IFAC-PapersOnLine 53, 6548–6554 (2020).

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

natureportfolio

19

www.nature.com/scientificreports/

59. Andersson, J. A. E., Gillis, J., Horn, G., Rawlings, J. B. & Diehl, M. CasADi: a software framework for nonlinear optimization and optimal control. Math. Program. Comput. 11, 1–36 (2019).

60. Schwenzer, M., Ay, M., Bergs, T. & Abel, D. Review on model predictive control: an engineering perspective. Int. J. Adv. Manuf. Technol. 117, 1327–1349 (2021).

61. Meier, L., Honegger, D. & Pollefeys, M. PX4: A node-based multithreaded open source robotics framework for deeply embedded platforms. In 2015 IEEE International Conference on Robotics and Automation (ICRA), Vol. 2015-June, 6235–6240 (IEEE, 2015).

62. Koubaa, A. et al. Micro air vehicle link (MAVlink) in a nutshell: A survey. IEEE Access 7, 87658–87680 (2019).

63. Foundation, O. S. R. Robotic Operating system website (2015).

64. Chen, S., Chen, H., Zhou, W., Wen, C. Y. & Li, B. End-to-End UAV Simulation for Visual SLAM and Navigation. arXiv preprint [arXiv:2012.00298](http://arxiv.org/abs/2012.00298) (2020).

65. Bodie, K. et al. An omnidirectional aerial manipulation platform for contact-based inspection. In Robotics: Science and Systems XV, [https://doi.org/10.15607/RSS.2019.XV.019](https://doi.org/10.15607/RSS.2019.XV.019) (Robotics: Science and Systems Foundation, 2019). [arXiv:1905.03502](http://arxiv.org/abs/1905.03502).

66. Liao, B., Hua, C., Xu, Q., Cao, X. & Li, S. Inter-robot management via neighboring robot sensing and measurement using a zeroing neural dynamics approach. Expert Syst. Appl. 244, 122938. [https://doi.org/10.1016/j.eswa.2023.122938](https://doi.org/10.1016/j.eswa.2023.122938) (2024).

## Acknowledgements

This research was funded in whole, or in part, by the Luxembourg National Research Fund (FNR), COSAMOS Project, ref. IC22/IS/17432865/COSAMOS. For the purpose of open access, and in fulfilment of the obligations arising from the grant agreement, the author has applied a Creative Commons Attribution 4.0 International (CC BY 4.0) license to any Author Accepted Manuscript version arising from this submission.

## Author contributions

Conceptualization, H.V., P.K.; Methodology, P.K., H.R.N.; Software and Validation, P.K.; Writing - Original Draft, P.K., H.R.N.; Writing - Review & Editing, P.K., H.R.N., H.V.; Supervision, H.V. All authors provided critical feedback and helped shape the research and manuscript and have read and agreed to the published version of the manuscript.

## Additional information

**Supplementary Information** The online version contains supplementary material available at [https://doi.org/10.1038/s41598-024-62416-1](https://doi.org/10.1038/s41598-024-62416-1).

**Correspondence** and requests for materials should be addressed to H.R.N.

**Reprints and permissions information** is available at www.nature.com/reprints.

**Publisher’s note** Springer Nature remains neutral with regard to jurisdictional claims in published maps and institutional affiliations.

![Image block](doc:477bc10/tier:standard/page:20/block:19)

Cc **Open Access** This article is licensed under a Creative Commons Attribution 4.0 International BY License, which permits use, sharing, adaptation, distribution and reproduction in any medium or format, as long as you give appropriate credit to the original author(s) and the source, provide a link to the Creative Commons licence, and indicate if changes were made. The images or other third party material in this article are included in the article’s Creative Commons licence, unless indicated otherwise in a credit line to the material. If material is not included in the article’s Creative Commons licence and your intended use is not permitted by statutory regulation or exceeds the permitted use, you will need to obtain permission directly from the copyright holder. To view a copy of this licence, visit [http://creativecommons.org/licenses/by/4.0/](http://creativecommons.org/licenses/by/4.0/).

© The Author(s) 2024

Scientific Reports | (2024) 14:11968 |

https://doi.org/10.1038/s41598-024-62416-1

natureportfolio

20