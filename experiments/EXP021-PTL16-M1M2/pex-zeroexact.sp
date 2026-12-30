* Analytical 0-ohm node equivalence only; original PEX retained.
* Extracted by KLayout with the ASAP7 LVS deck, with wire capacitances
* Use with: .lib $PDK_ROOT/asap7/libs.tech/ngspice/models/asap7.lib tt

* cell FA16_PTL_12T_R
* pin A
* pin B
* pin CI
* pin CO
* pin S
* pin VDD
* pin VSS
* pin VSUB
* pin VWELL
.SUBCKT FA16_PTL_12T_R A B CI CO S VDD VSS VSUB VWELL
* device instance $1 r0 *1 0.081,0.054 nmos_rvt
X1 VSS.1 \$6.4 \$3.2 VSUB nmos_rvt l=20n nfin=2
* device instance $2 r0 *1 0.243,0.054 nmos_rvt
X2 \$6.3 \$4.2 A.1 VSUB nmos_rvt l=20n nfin=2
* device instance $3 r0 *1 0.297,0.054 nmos_rvt
X3 \$4.1 A.2 \$6.3 VSUB nmos_rvt l=20n nfin=2
* device instance $4 r0 *1 0.351,0.054 nmos_rvt
X4 VSS.1 B.4 \$4.1 VSUB nmos_rvt l=20n nfin=2
* device instance $5 r0 *1 0.081,0.378 nmos_rvt
X5 S.0 CI.1 \$3.6 VSUB nmos_rvt l=20n nfin=2
* device instance $6 r0 *1 0.243,0.378 nmos_rvt
X6 CI.4 \$3.4 S.2 VSUB nmos_rvt l=20n nfin=2
* device instance $7 r0 *1 0.297,0.378 nmos_rvt
X7 CO.2 \$6.8 CI.4 VSUB nmos_rvt l=20n nfin=2
* device instance $8 r0 *1 0.351,0.378 nmos_rvt
X8 B.6 \$3.5 CO.2 VSUB nmos_rvt l=20n nfin=2
* device instance $9 r0 *1 0.081,0.162 pmos_rvt
X9 VDD.1 \$6.4 \$3.3 VWELL pmos_rvt l=20n nfin=2
* device instance $10 r0 *1 0.135,0.162 pmos_rvt
X10 \$4.3 B.2 VDD.1 VWELL pmos_rvt l=20n nfin=2
* device instance $11 r0 *1 0.297,0.162 pmos_rvt
X11 \$6.5 A.2 B.3 VWELL pmos_rvt l=20n nfin=2
* device instance $12 r0 *1 0.351,0.162 pmos_rvt
X12 A.3 B.4 \$6.5 VWELL pmos_rvt l=20n nfin=2
* device instance $13 r0 *1 0.081,0.27 pmos_rvt
X13 S.1 CI.1 \$6.6 VWELL pmos_rvt l=20n nfin=2
* device instance $14 r0 *1 0.135,0.27 pmos_rvt
X14 CI.2 \$6.7 S.1 VWELL pmos_rvt l=20n nfin=2
* device instance $15 r0 *1 0.297,0.27 pmos_rvt
X15 CO \$6.8 B.5 VWELL pmos_rvt l=20n nfin=2
* device instance $16 r0 *1 0.351,0.27 pmos_rvt
X16 CI.3 \$3.5 CO VWELL pmos_rvt l=20n nfin=2
* device instance $17 r0 *1 0,0 CPAR
Cp17 VSS VSUB 7.16643e-17
* device instance $18 r0 *1 0,0 CPAR
Cp18 \$3 VSUB 4.39735e-17
* device instance $19 r0 *1 0,0 CPAR
Cp19 \$4 VSUB 2.62097e-17
* device instance $20 r0 *1 0,0 CPAR
Cp20 A VSUB 2.31775e-17
* device instance $21 r0 *1 0,0 CPAR
Cp21 \$6 VSUB 1.09647e-16
* device instance $22 r0 *1 0,0 CPAR
Cp22 B VSUB 4.54944e-17
* device instance $23 r0 *1 0,0 CPAR
Cp23 VDD VSUB 2.6857e-17
* device instance $24 r0 *1 0,0 CPAR
Cp24 CI VSUB 4.01212e-17
* device instance $25 r0 *1 0,0 CPAR
Cp25 S VSUB 1.8074e-17
* device instance $26 r0 *1 0,0 CPAR
Cp26 CO VSUB 9.5299e-18
* device instance $27 r0 *1 0,0 CPAR
Cp27 \$3 VSS 3.94155e-18
* device instance $28 r0 *1 0,0 CPAR
Cp28 \$4 VSS 5.12825e-18
* device instance $29 r0 *1 0,0 CPAR
Cp29 A VSS 1.98377e-18
* device instance $30 r0 *1 0,0 CPAR
Cp30 \$6 VSS 1.85386e-17
* device instance $31 r0 *1 0,0 CPAR
Cp31 B VSS 6.12777e-18
* device instance $32 r0 *1 0,0 CPAR
Cp32 CI VSS 2.88471e-18
* device instance $33 r0 *1 0,0 CPAR
Cp33 S VSS 3.41883e-18
* device instance $34 r0 *1 0,0 CPAR
Cp34 CO VSS 1.70942e-18
* device instance $35 r0 *1 0,0 CPAR
Cp35 \$3 \$6 3.50925e-17
* device instance $36 r0 *1 0,0 CPAR
Cp36 \$3 B 9.05099e-18
* device instance $37 r0 *1 0,0 CPAR
Cp37 \$3 VDD 3.44367e-18
* device instance $38 r0 *1 0,0 CPAR
Cp38 \$3 CI 2.97266e-17
* device instance $39 r0 *1 0,0 CPAR
Cp39 \$3 S 5.69476e-18
* device instance $40 r0 *1 0,0 CPAR
Cp40 \$3 CO 8.1721e-18
* device instance $41 r0 *1 0,0 CPAR
Cp41 \$4 A 1.72203e-17
* device instance $42 r0 *1 0,0 CPAR
Cp42 \$4 \$6 2.19802e-17
* device instance $43 r0 *1 0,0 CPAR
Cp43 \$4 B 1.04717e-17
* device instance $44 r0 *1 0,0 CPAR
Cp44 \$4 VDD 1.97077e-18
* device instance $45 r0 *1 0,0 CPAR
Cp45 \$4 CI 4.98812e-19
* device instance $46 r0 *1 0,0 CPAR
Cp46 \$6 A 1.9043e-17
* device instance $47 r0 *1 0,0 CPAR
Cp47 A B 1.63308e-17
* device instance $48 r0 *1 0,0 CPAR
Cp48 A VDD 2.349e-18
* device instance $49 r0 *1 0,0 CPAR
Cp49 A CI 4.98812e-19
* device instance $50 r0 *1 0,0 CPAR
Cp50 \$6 B 4.7222e-17
* device instance $51 r0 *1 0,0 CPAR
Cp51 \$6 VDD 1.76023e-17
* device instance $52 r0 *1 0,0 CPAR
Cp52 \$6 CI 4.54269e-17
* device instance $53 r0 *1 0,0 CPAR
Cp53 \$6 S 1.82964e-17
* device instance $54 r0 *1 0,0 CPAR
Cp54 \$6 CO 1.09705e-17
* device instance $55 r0 *1 0,0 CPAR
Cp55 B VDD 9.68981e-18
* device instance $56 r0 *1 0,0 CPAR
Cp56 B CI 1.53507e-17
* device instance $57 r0 *1 0,0 CPAR
Cp57 B CO 4.30419e-18
* device instance $58 r0 *1 0,0 CPAR
Cp58 CI VDD 5.12825e-18
* device instance $59 r0 *1 0,0 CPAR
Cp59 S VDD 1.70942e-18
* device instance $60 r0 *1 0,0 CPAR
Cp60 CO VDD 1.70942e-18
* device instance $61 r0 *1 0,0 CPAR
Cp61 CI S 1.73306e-17
* device instance $62 r0 *1 0,0 CPAR
Cp62 CI CO 6.2009e-18
* device instance $63 r0 *1 0,0 CPAR
Cp63 VDD VSS 2.15152e-19
* device instance $64 r0 *1 0,0 RWIRE
Rw64 VSS VSS.7 0.844749
* device instance $65 r0 *1 0,0 RWIRE
Rw65 VSS.7 VSS.2 1.6895
* device instance $66 r0 *1 0,0 RWIRE
Rw66 VSS.2 VSS.8 1.6895
* device instance $67 r0 *1 0,0 RWIRE
Rw67 VSS.8 VSS.4 1.6895
* device instance $68 r0 *1 0,0 RWIRE
Rw68 VSS.4 VSS.1 1.6895
* device instance $69 r0 *1 0,0 RWIRE
Rw69 VSS.1 VSS.3 1.6895
* device instance $70 r0 *1 0,0 RWIRE
Rw70 VSS.3 VSS.5 1.6895
* device instance $71 r0 *1 0,0 RWIRE
Rw71 VSS.5 VSS.6 1.6895
* device instance $72 r0 *1 0,0 RWIRE
Rw72 VSS.6 VSS.9 1.6895
* device instance $73 r0 *1 0,0 RWIRE
Rw73 VSS.1 VSS.2 0.001
* device instance $74 r0 *1 0,0 RWIRE
Rw74 VSS.1 VSS.3 0.001
* device instance $75 r0 *1 0,0 RWIRE
Rw75 VSS.1 VSS.4 0.001
* device instance $76 r0 *1 0,0 RWIRE
Rw76 VSS.1 VSS.5 0.001
* device instance $77 r0 *1 0,0 RWIRE
Rw77 VSS.1 VSS.6 0.001
* device instance $78 r0 *1 0,0 RWIRE
Rw78 VSS.1 VSS.7 0.001
* device instance $79 r0 *1 0,0 RWIRE
Rw79 VSS.1 VSS.8 0.001
* device instance $80 r0 *1 0,0 RWIRE
Rw80 VSS.1 VSS.9 0.001
* device instance $81 r0 *1 0,0 RWIRE
Rw81 VSS.1 VSS.2 0.001
* device instance $82 r0 *1 0,0 RWIRE
Rw82 VSS.1 VSS.3 0.001
* device instance $83 r0 *1 0,0 RWIRE
Rw83 VSS.1 VSS.4 0.001
* device instance $84 r0 *1 0,0 RWIRE
Rw84 VSS.1 VSS.5 0.001
* device instance $85 r0 *1 0,0 RWIRE
Rw85 VSS.1 VSS.6 0.001
* device instance $86 r0 *1 0,0 RWIRE
Rw86 VSS.1 VSS.7 0.001
* device instance $87 r0 *1 0,0 RWIRE
Rw87 VSS.1 VSS.8 0.001
* device instance $88 r0 *1 0,0 RWIRE
Rw88 VSS.1 VSS.9 0.001
* device instance $89 r0 *1 0,0 RWIRE
Rw89 \$3.3 \$3.2 4.50533
* device instance $90 r0 *1 0,0 RWIRE
Rw90 \$3 \$3.1 5.26248
* device instance $91 r0 *1 0,0 RWIRE
Rw91 \$3.1 \$3.3 19.3875
* device instance $92 r0 *1 0,0 RWIRE
Rw92 \$3 \$3.4 18.6089
* device instance $93 r0 *1 0,0 RWIRE
Rw93 \$3.1 \$3.6 20.0158
* device instance $94 r0 *1 0,0 RWIRE
Rw94 \$3 \$3.5 21.8027
* device instance $95 r0 *1 0,0 RWIRE
Rw95 \$4 \$4.2 19.4527
* device instance $96 r0 *1 0,0 RWIRE
Rw96 \$4 \$4.1 19.6067
* device instance $97 r0 *1 0,0 RWIRE
Rw97 \$4 \$4.3 24.112
* device instance $98 r0 *1 0,0 RWIRE
Rw98 A.0 A 2.40671
* device instance $99 r0 *1 0,0 RWIRE
Rw99 A.1 A 20.0158
* device instance $100 r0 *1 0,0 RWIRE
Rw100 A.0 A.2 17.7632
* device instance $101 r0 *1 0,0 RWIRE
Rw101 A.0 A.3 21.2962
* device instance $102 r0 *1 0,0 RWIRE
Rw102 \$6.2 \$6.4 1.12633
* device instance $103 r0 *1 0,0 RWIRE
Rw103 \$6 \$6.1 1.3369
* device instance $104 r0 *1 0,0 RWIRE
Rw104 \$6 \$6.3 18.7328
* device instance $105 r0 *1 0,0 RWIRE
Rw105 \$6.1 \$6.5 20.141
* device instance $106 r0 *1 0,0 RWIRE
Rw106 \$6 \$6.4 23.9892
* device instance $107 r0 *1 0,0 RWIRE
Rw107 \$6.2 \$6.6 40.3158
* device instance $108 r0 *1 0,0 RWIRE
Rw108 \$6.7 \$6.2 48.4508
* device instance $109 r0 *1 0,0 RWIRE
Rw109 \$6.8 \$6.1 104.607
* device instance $110 r0 *1 0,0 RWIRE
Rw110 B.0 B.1 2.40671
* device instance $111 r0 *1 0,0 RWIRE
Rw111 B.0 B.3 17.2
* device instance $112 r0 *1 0,0 RWIRE
Rw112 B.0 B 4.01119
* device instance $113 r0 *1 0,0 RWIRE
Rw113 B.2 B 19.4527
* device instance $114 r0 *1 0,0 RWIRE
Rw114 B.1 B.4 19.4527
* device instance $115 r0 *1 0,0 RWIRE
Rw115 B.0 B.5 18.4004
* device instance $116 r0 *1 0,0 RWIRE
Rw116 B.1 B.6 24.1085
* device instance $117 r0 *1 0,0 RWIRE
Rw117 VDD VDD.1 0.844749
* device instance $118 r0 *1 0,0 RWIRE
Rw118 VDD.1 VDD.2 1.6895
* device instance $119 r0 *1 0,0 RWIRE
Rw119 VDD.2 VDD.3 1.6895
* device instance $120 r0 *1 0,0 RWIRE
Rw120 VDD.3 VDD.4 1.6895
* device instance $121 r0 *1 0,0 RWIRE
Rw121 VDD.4 VDD.5 1.6895
* device instance $122 r0 *1 0,0 RWIRE
Rw122 VDD.5 VDD.6 1.6895
* device instance $123 r0 *1 0,0 RWIRE
Rw123 VDD.6 VDD.7 1.6895
* device instance $124 r0 *1 0,0 RWIRE
Rw124 VDD.7 VDD.8 1.6895
* device instance $125 r0 *1 0,0 RWIRE
Rw125 VDD.8 VDD.9 1.6895
* device instance $126 r0 *1 0,0 RWIRE
Rw126 VDD.1 VDD.2 0.001
* device instance $127 r0 *1 0,0 RWIRE
Rw127 VDD.1 VDD.3 0.001
* device instance $128 r0 *1 0,0 RWIRE
Rw128 VDD.1 VDD.4 0.001
* device instance $129 r0 *1 0,0 RWIRE
Rw129 VDD.1 VDD.5 0.001
* device instance $130 r0 *1 0,0 RWIRE
Rw130 VDD.1 VDD.6 0.001
* device instance $131 r0 *1 0,0 RWIRE
Rw131 VDD.1 VDD.7 0.001
* device instance $132 r0 *1 0,0 RWIRE
Rw132 VDD.1 VDD.8 0.001
* device instance $133 r0 *1 0,0 RWIRE
Rw133 VDD.1 VDD.9 0.001
* device instance $134 r0 *1 0,0 RWIRE
Rw134 VDD.1 VDD.2 0.001
* device instance $135 r0 *1 0,0 RWIRE
Rw135 VDD.1 VDD.3 0.001
* device instance $136 r0 *1 0,0 RWIRE
Rw136 VDD.1 VDD.4 0.001
* device instance $137 r0 *1 0,0 RWIRE
Rw137 VDD.1 VDD.5 0.001
* device instance $138 r0 *1 0,0 RWIRE
Rw138 VDD.1 VDD.6 0.001
* device instance $139 r0 *1 0,0 RWIRE
Rw139 VDD.1 VDD.7 0.001
* device instance $140 r0 *1 0,0 RWIRE
Rw140 VDD.1 VDD.8 0.001
* device instance $141 r0 *1 0,0 RWIRE
Rw141 VDD.1 VDD.9 0.001
* device instance $142 r0 *1 0,0 RWIRE
Rw142 CI.1 CI 19.4527
* device instance $143 r0 *1 0,0 RWIRE
Rw143 CI.2 CI 19.6067
* device instance $144 r0 *1 0,0 RWIRE
Rw144 CI.0 CI.4 18.8895
* device instance $145 r0 *1 0,0 RWIRE
Rw145 CI.0 CI.2 23.2248
* device instance $146 r0 *1 0,0 RWIRE
Rw146 CI.0 CI.3 23.2248
* device instance $147 r0 *1 0,0 RWIRE
Rw147 S.0 S.1 4.50533
* device instance $148 r0 *1 0,0 RWIRE
Rw148 S.0 S 17.2
* device instance $149 r0 *1 0,0 RWIRE
Rw149 S.2 S 20.409
* device instance $150 r0 *1 0,0 RWIRE
Rw150 CO.2 CO 4.50533
* device instance $151 r0 *1 0,0 RWIRE
.ENDS FA16_PTL_12T_R
