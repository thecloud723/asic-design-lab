* Extracted by KLayout with the ASAP7 LVS deck, with wire capacitances
* Use with: .lib $PDK_ROOT/asap7/libs.tech/ngspice/models/asap7.lib tt

* cell FA16_TAP_FIXED
* pin A
* pin B
* pin CI
* pin CO
* pin S
* pin VDD
* pin VSS
* pin VSUB
.SUBCKT FA16_TAP_FIXED A B CI CO S VDD VSS VSUB
* device instance $1 r0 *1 0.081,0.054 nmos_rvt
X1 VSS \$5.4 \$2.2 VSS nmos_rvt l=20n nfin=2
* device instance $2 r0 *1 0.243,0.054 nmos_rvt
X2 \$5.3 \$3.2 A.1 VSS nmos_rvt l=20n nfin=2
* device instance $3 r0 *1 0.297,0.054 nmos_rvt
X3 \$3.1 A.2 \$5.3 VSS nmos_rvt l=20n nfin=2
* device instance $4 r0 *1 0.351,0.054 nmos_rvt
X4 VSS B.4 \$3.1 VSS nmos_rvt l=20n nfin=2
* device instance $5 r0 *1 0.081,0.378 nmos_rvt
X5 S CI.1 \$2.6 VSS nmos_rvt l=20n nfin=2
* device instance $6 r0 *1 0.243,0.378 nmos_rvt
X6 CI.4 \$2.4 S.2 VSS nmos_rvt l=20n nfin=2
* device instance $7 r0 *1 0.297,0.378 nmos_rvt
X7 CO.1 \$5.8 CI.4 VSS nmos_rvt l=20n nfin=2
* device instance $8 r0 *1 0.351,0.378 nmos_rvt
X8 B.6 \$2.5 CO.1 VSS nmos_rvt l=20n nfin=2
* device instance $9 r0 *1 0.081,0.162 pmos_rvt
X9 VDD \$5.4 \$2.3 VDD pmos_rvt l=20n nfin=2
* device instance $10 r0 *1 0.135,0.162 pmos_rvt
X10 \$3.3 B.2 VDD VDD pmos_rvt l=20n nfin=2
* device instance $11 r0 *1 0.297,0.162 pmos_rvt
X11 \$5.5 A.2 B.3 VDD pmos_rvt l=20n nfin=2
* device instance $12 r0 *1 0.351,0.162 pmos_rvt
X12 A.3 B.4 \$5.5 VDD pmos_rvt l=20n nfin=2
* device instance $13 r0 *1 0.081,0.27 pmos_rvt
X13 S.1 CI.1 \$5.6 VDD pmos_rvt l=20n nfin=2
* device instance $14 r0 *1 0.135,0.27 pmos_rvt
X14 CI.2 \$5.7 S.1 VDD pmos_rvt l=20n nfin=2
* device instance $15 r0 *1 0.297,0.27 pmos_rvt
X15 CO \$5.8 B.5 VDD pmos_rvt l=20n nfin=2
* device instance $16 r0 *1 0.351,0.27 pmos_rvt
X16 CI.3 \$2.5 CO VDD pmos_rvt l=20n nfin=2
* device instance $17 r0 *1 0,0 CPAR
Cp17 VSS VSUB 8.20605e-17
* device instance $18 r0 *1 0,0 CPAR
Cp18 \$2 VSUB 4.39735e-17
* device instance $19 r0 *1 0,0 CPAR
Cp19 \$3 VSUB 2.62097e-17
* device instance $20 r0 *1 0,0 CPAR
Cp20 A VSUB 2.31775e-17
* device instance $21 r0 *1 0,0 CPAR
Cp21 \$5 VSUB 1.09647e-16
* device instance $22 r0 *1 0,0 CPAR
Cp22 B VSUB 4.54944e-17
* device instance $23 r0 *1 0,0 CPAR
Cp23 VDD VSUB 3.20551e-17
* device instance $24 r0 *1 0,0 CPAR
Cp24 CI VSUB 4.01212e-17
* device instance $25 r0 *1 0,0 CPAR
Cp25 S VSUB 1.8074e-17
* device instance $26 r0 *1 0,0 CPAR
Cp26 CO VSUB 9.5299e-18
* device instance $27 r0 *1 0,0 CPAR
Cp27 \$2 VSS 3.94155e-18
* device instance $28 r0 *1 0,0 CPAR
Cp28 \$3 VSS 5.12825e-18
* device instance $29 r0 *1 0,0 CPAR
Cp29 A VSS 1.98377e-18
* device instance $30 r0 *1 0,0 CPAR
Cp30 \$5 VSS 1.85386e-17
* device instance $31 r0 *1 0,0 CPAR
Cp31 B VSS 6.12777e-18
* device instance $32 r0 *1 0,0 CPAR
Cp32 CI VSS 2.88471e-18
* device instance $33 r0 *1 0,0 CPAR
Cp33 S VSS 3.41883e-18
* device instance $34 r0 *1 0,0 CPAR
Cp34 CO VSS 1.70942e-18
* device instance $35 r0 *1 0,0 CPAR
Cp35 \$2 \$5 3.50925e-17
* device instance $36 r0 *1 0,0 CPAR
Cp36 \$2 B 9.05099e-18
* device instance $37 r0 *1 0,0 CPAR
Cp37 \$2 VDD 3.44367e-18
* device instance $38 r0 *1 0,0 CPAR
Cp38 \$2 CI 2.97266e-17
* device instance $39 r0 *1 0,0 CPAR
Cp39 \$2 S 5.69476e-18
* device instance $40 r0 *1 0,0 CPAR
Cp40 \$2 CO 8.1721e-18
* device instance $41 r0 *1 0,0 CPAR
Cp41 \$3 A 1.72203e-17
* device instance $42 r0 *1 0,0 CPAR
Cp42 \$3 \$5 2.19802e-17
* device instance $43 r0 *1 0,0 CPAR
Cp43 \$3 B 1.04717e-17
* device instance $44 r0 *1 0,0 CPAR
Cp44 \$3 VDD 1.97077e-18
* device instance $45 r0 *1 0,0 CPAR
Cp45 \$3 CI 4.98812e-19
* device instance $46 r0 *1 0,0 CPAR
Cp46 \$5 A 1.9043e-17
* device instance $47 r0 *1 0,0 CPAR
Cp47 A B 1.63308e-17
* device instance $48 r0 *1 0,0 CPAR
Cp48 A VDD 2.349e-18
* device instance $49 r0 *1 0,0 CPAR
Cp49 A CI 4.98812e-19
* device instance $50 r0 *1 0,0 CPAR
Cp50 \$5 B 4.7222e-17
* device instance $51 r0 *1 0,0 CPAR
Cp51 \$5 VDD 1.76023e-17
* device instance $52 r0 *1 0,0 CPAR
Cp52 \$5 CI 4.54269e-17
* device instance $53 r0 *1 0,0 CPAR
Cp53 \$5 S 1.82964e-17
* device instance $54 r0 *1 0,0 CPAR
Cp54 \$5 CO 1.09705e-17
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
Rw64 VSS.5 VSS 1.6895
* device instance $65 r0 *1 0,0 RWIRE
Rw65 VSS VSS.6 1.6895
* device instance $66 r0 *1 0,0 RWIRE
Rw66 VSS.6 VSS.2 1.6895
* device instance $67 r0 *1 0,0 RWIRE
Rw67 VSS.2 VSS.8 1.6895
* device instance $68 r0 *1 0,0 RWIRE
Rw68 VSS.8 VSS.1 1.6895
* device instance $69 r0 *1 0,0 RWIRE
Rw69 VSS.1 VSS.3 1.6895
* device instance $70 r0 *1 0,0 RWIRE
Rw70 VSS.3 VSS.4 1.6895
* device instance $71 r0 *1 0,0 RWIRE
Rw71 VSS.7 VSS.9 3.379
* device instance $72 r0 *1 0,0 RWIRE
Rw72 VSS.4 VSS.7 1.6895
* device instance $73 r0 *1 0,0 RWIRE
Rw73 VSS VSS.1 0.001
* device instance $74 r0 *1 0,0 RWIRE
Rw74 VSS VSS.2 0.001
* device instance $75 r0 *1 0,0 RWIRE
Rw75 VSS VSS.3 0.001
* device instance $76 r0 *1 0,0 RWIRE
Rw76 VSS VSS.4 0.001
* device instance $77 r0 *1 0,0 RWIRE
Rw77 VSS VSS.5 0.001
* device instance $78 r0 *1 0,0 RWIRE
Rw78 VSS VSS.6 0.001
* device instance $79 r0 *1 0,0 RWIRE
Rw79 VSS VSS.7 0.001
* device instance $80 r0 *1 0,0 RWIRE
Rw80 VSS VSS.8 0.001
* device instance $81 r0 *1 0,0 RWIRE
Rw81 VSS VSS.9 0.001
* device instance $82 r0 *1 0,0 RWIRE
Rw82 VSS VSS.1 0.001
* device instance $83 r0 *1 0,0 RWIRE
Rw83 VSS VSS.2 0.001
* device instance $84 r0 *1 0,0 RWIRE
Rw84 VSS VSS.3 0.001
* device instance $85 r0 *1 0,0 RWIRE
Rw85 VSS VSS.4 0.001
* device instance $86 r0 *1 0,0 RWIRE
Rw86 VSS VSS.5 0.001
* device instance $87 r0 *1 0,0 RWIRE
Rw87 VSS VSS.6 0.001
* device instance $88 r0 *1 0,0 RWIRE
Rw88 VSS VSS.7 0.001
* device instance $89 r0 *1 0,0 RWIRE
Rw89 VSS VSS.8 0.001
* device instance $90 r0 *1 0,0 RWIRE
Rw90 VSS VSS.9 0.001
* device instance $91 r0 *1 0,0 RWIRE
Rw91 VSS VSS.1 0.001
* device instance $92 r0 *1 0,0 RWIRE
Rw92 VSS VSS.2 0.001
* device instance $93 r0 *1 0,0 RWIRE
Rw93 VSS VSS.3 0.001
* device instance $94 r0 *1 0,0 RWIRE
Rw94 VSS VSS.4 0.001
* device instance $95 r0 *1 0,0 RWIRE
Rw95 VSS VSS.5 0.001
* device instance $96 r0 *1 0,0 RWIRE
Rw96 VSS VSS.6 0.001
* device instance $97 r0 *1 0,0 RWIRE
Rw97 VSS VSS.7 0.001
* device instance $98 r0 *1 0,0 RWIRE
Rw98 VSS VSS.8 0.001
* device instance $99 r0 *1 0,0 RWIRE
Rw99 VSS VSS.9 0.001
* device instance $100 r0 *1 0,0 RWIRE
Rw100 VSS VSS.1 0.001
* device instance $101 r0 *1 0,0 RWIRE
Rw101 VSS VSS.2 0.001
* device instance $102 r0 *1 0,0 RWIRE
Rw102 VSS VSS.3 0.001
* device instance $103 r0 *1 0,0 RWIRE
Rw103 VSS VSS.4 0.001
* device instance $104 r0 *1 0,0 RWIRE
Rw104 VSS VSS.5 0.001
* device instance $105 r0 *1 0,0 RWIRE
Rw105 VSS VSS.6 0.001
* device instance $106 r0 *1 0,0 RWIRE
Rw106 VSS VSS.7 0.001
* device instance $107 r0 *1 0,0 RWIRE
Rw107 VSS VSS.8 0.001
* device instance $108 r0 *1 0,0 RWIRE
Rw108 VSS VSS.9 0.001
* device instance $109 r0 *1 0,0 RWIRE
Rw109 \$2.3 \$2.2 4.50533
* device instance $110 r0 *1 0,0 RWIRE
Rw110 \$2 \$2.1 5.26248
* device instance $111 r0 *1 0,0 RWIRE
Rw111 \$2.1 \$2.3 19.3875
* device instance $112 r0 *1 0,0 RWIRE
Rw112 \$2 \$2.4 18.6089
* device instance $113 r0 *1 0,0 RWIRE
Rw113 \$2.1 \$2.6 20.0158
* device instance $114 r0 *1 0,0 RWIRE
Rw114 \$2 \$2.5 21.8027
* device instance $115 r0 *1 0,0 RWIRE
Rw115 \$3 \$3.2 19.4527
* device instance $116 r0 *1 0,0 RWIRE
Rw116 \$3 \$3.1 19.6067
* device instance $117 r0 *1 0,0 RWIRE
Rw117 \$3 \$3.3 24.112
* device instance $118 r0 *1 0,0 RWIRE
Rw118 A A.2 17.7632
* device instance $119 r0 *1 0,0 RWIRE
Rw119 A A.1 22.4225
* device instance $120 r0 *1 0,0 RWIRE
Rw120 A A.3 21.2962
* device instance $121 r0 *1 0,0 RWIRE
Rw121 \$5.2 \$5.4 1.12633
* device instance $122 r0 *1 0,0 RWIRE
Rw122 \$5 \$5.1 1.3369
* device instance $123 r0 *1 0,0 RWIRE
Rw123 \$5 \$5.3 18.7328
* device instance $124 r0 *1 0,0 RWIRE
Rw124 \$5.1 \$5.5 20.141
* device instance $125 r0 *1 0,0 RWIRE
Rw125 \$5 \$5.4 23.9892
* device instance $126 r0 *1 0,0 RWIRE
Rw126 \$5.2 \$5.6 40.3158
* device instance $127 r0 *1 0,0 RWIRE
Rw127 \$5.7 \$5.2 48.4508
* device instance $128 r0 *1 0,0 RWIRE
Rw128 \$5.8 \$5.1 104.607
* device instance $129 r0 *1 0,0 RWIRE
Rw129 B B.1 2.40671
* device instance $130 r0 *1 0,0 RWIRE
Rw130 B B.3 17.2
* device instance $131 r0 *1 0,0 RWIRE
Rw131 B.1 B.4 19.4527
* device instance $132 r0 *1 0,0 RWIRE
Rw132 B B.2 23.4639
* device instance $133 r0 *1 0,0 RWIRE
Rw133 B B.5 18.4004
* device instance $134 r0 *1 0,0 RWIRE
Rw134 B.1 B.6 24.1085
* device instance $135 r0 *1 0,0 RWIRE
Rw135 VDD VDD.1 1.6895
* device instance $136 r0 *1 0,0 RWIRE
Rw136 VDD.1 VDD.2 1.6895
* device instance $137 r0 *1 0,0 RWIRE
Rw137 VDD.2 VDD.3 1.6895
* device instance $138 r0 *1 0,0 RWIRE
Rw138 VDD.3 VDD.4 1.6895
* device instance $139 r0 *1 0,0 RWIRE
Rw139 VDD.4 VDD.5 1.6895
* device instance $140 r0 *1 0,0 RWIRE
Rw140 VDD.5 VDD.6 1.6895
* device instance $141 r0 *1 0,0 RWIRE
Rw141 VDD.6 VDD.7 1.6895
* device instance $142 r0 *1 0,0 RWIRE
Rw142 VDD.7 VDD.8 1.6895
* device instance $143 r0 *1 0,0 RWIRE
Rw143 VDD.8 VDD.9 3.379
* device instance $144 r0 *1 0,0 RWIRE
Rw144 VDD VDD.1 0.001
* device instance $145 r0 *1 0,0 RWIRE
Rw145 VDD VDD.2 0.001
* device instance $146 r0 *1 0,0 RWIRE
Rw146 VDD VDD.3 0.001
* device instance $147 r0 *1 0,0 RWIRE
Rw147 VDD VDD.4 0.001
* device instance $148 r0 *1 0,0 RWIRE
Rw148 VDD VDD.5 0.001
* device instance $149 r0 *1 0,0 RWIRE
Rw149 VDD VDD.6 0.001
* device instance $150 r0 *1 0,0 RWIRE
Rw150 VDD VDD.7 0.001
* device instance $151 r0 *1 0,0 RWIRE
Rw151 VDD VDD.8 0.001
* device instance $152 r0 *1 0,0 RWIRE
Rw152 VDD VDD.9 0.001
* device instance $153 r0 *1 0,0 RWIRE
Rw153 VDD VDD.1 0.001
* device instance $154 r0 *1 0,0 RWIRE
Rw154 VDD VDD.2 0.001
* device instance $155 r0 *1 0,0 RWIRE
Rw155 VDD VDD.3 0.001
* device instance $156 r0 *1 0,0 RWIRE
Rw156 VDD VDD.4 0.001
* device instance $157 r0 *1 0,0 RWIRE
Rw157 VDD VDD.5 0.001
* device instance $158 r0 *1 0,0 RWIRE
Rw158 VDD VDD.6 0.001
* device instance $159 r0 *1 0,0 RWIRE
Rw159 VDD VDD.7 0.001
* device instance $160 r0 *1 0,0 RWIRE
Rw160 VDD VDD.8 0.001
* device instance $161 r0 *1 0,0 RWIRE
Rw161 VDD VDD.9 0.001
* device instance $162 r0 *1 0,0 RWIRE
Rw162 VDD VDD.1 0.001
* device instance $163 r0 *1 0,0 RWIRE
Rw163 VDD VDD.2 0.001
* device instance $164 r0 *1 0,0 RWIRE
Rw164 VDD VDD.3 0.001
* device instance $165 r0 *1 0,0 RWIRE
Rw165 VDD VDD.4 0.001
* device instance $166 r0 *1 0,0 RWIRE
Rw166 VDD VDD.5 0.001
* device instance $167 r0 *1 0,0 RWIRE
Rw167 VDD VDD.6 0.001
* device instance $168 r0 *1 0,0 RWIRE
Rw168 VDD VDD.7 0.001
* device instance $169 r0 *1 0,0 RWIRE
Rw169 VDD VDD.8 0.001
* device instance $170 r0 *1 0,0 RWIRE
Rw170 VDD VDD.9 0.001
* device instance $171 r0 *1 0,0 RWIRE
Rw171 VDD VDD.1 0.001
* device instance $172 r0 *1 0,0 RWIRE
Rw172 VDD VDD.2 0.001
* device instance $173 r0 *1 0,0 RWIRE
Rw173 VDD VDD.3 0.001
* device instance $174 r0 *1 0,0 RWIRE
Rw174 VDD VDD.4 0.001
* device instance $175 r0 *1 0,0 RWIRE
Rw175 VDD VDD.5 0.001
* device instance $176 r0 *1 0,0 RWIRE
Rw176 VDD VDD.6 0.001
* device instance $177 r0 *1 0,0 RWIRE
Rw177 VDD VDD.7 0.001
* device instance $178 r0 *1 0,0 RWIRE
Rw178 VDD VDD.8 0.001
* device instance $179 r0 *1 0,0 RWIRE
Rw179 VDD VDD.9 0.001
* device instance $180 r0 *1 0,0 RWIRE
Rw180 CI CI.4 18.8895
* device instance $181 r0 *1 0,0 RWIRE
Rw181 CI.1 CI.2 39.0594
* device instance $182 r0 *1 0,0 RWIRE
Rw182 CI CI.2 23.2248
* device instance $183 r0 *1 0,0 RWIRE
Rw183 CI CI.3 23.2248
* device instance $184 r0 *1 0,0 RWIRE
Rw184 S S.1 4.50533
* device instance $185 r0 *1 0,0 RWIRE
Rw185 S.2 S 37.609
* device instance $186 r0 *1 0,0 RWIRE
Rw186 CO.1 CO 4.50533
.ENDS FA16_TAP_FIXED
