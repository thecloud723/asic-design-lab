* Extracted by KLayout with the ASAP7 LVS deck, with wire capacitances
* Use with: .lib $PDK_ROOT/asap7/libs.tech/ngspice/models/asap7.lib tt

* cell FA16_RAMESH_2026
* pin A
* pin B
* pin CI
* pin CO
* pin S
* pin VDD
* pin VSS
* pin VSUB
* pin VWELL
.SUBCKT FA16_RAMESH_2026 A B CI CO S VDD VSS VSUB VWELL
* device instance $1 r0 *1 0.081,0.054 nmos_rvt
X1 \$3 B.2 VSS.1 VSUB nmos_rvt l=20n nfin=2
* device instance $2 r0 *1 0.135,0.054 nmos_rvt
X2 \$4.2 A.0 \$3 VSUB nmos_rvt l=20n nfin=2
* device instance $3 r0 *1 0.297,0.054 nmos_rvt
X3 \$5.1 A.4 B.1 VSUB nmos_rvt l=20n nfin=2
* device instance $4 r0 *1 0.351,0.054 nmos_rvt
X4 A.3 B.3 \$5.1 VSUB nmos_rvt l=20n nfin=2
* device instance $5 r0 *1 0.081,0.378 nmos_rvt
X5 S.2 CI.4 \$5.5 VSUB nmos_rvt l=20n nfin=2
* device instance $6 r0 *1 0.243,0.378 nmos_rvt
X6 CI.1 \$5.4 S.3 VSUB nmos_rvt l=20n nfin=2
* device instance $7 r0 *1 0.297,0.378 nmos_rvt
X7 CO.1 \$4.6 CI.1 VSUB nmos_rvt l=20n nfin=2
* device instance $8 r0 *1 0.351,0.378 nmos_rvt
X8 B.5 \$5.3 CO.1 VSUB nmos_rvt l=20n nfin=2
* device instance $9 r0 *1 0.081,0.162 pmos_rvt
X9 \$11 B.2 VDD.1 VWELL pmos_rvt l=20n nfin=2
* device instance $10 r0 *1 0.135,0.162 pmos_rvt
X10 \$5.2 A.0 \$11 VWELL pmos_rvt l=20n nfin=2
* device instance $11 r0 *1 0.297,0.162 pmos_rvt
X11 \$4.3 A.4 B.4 VWELL pmos_rvt l=20n nfin=2
* device instance $12 r0 *1 0.351,0.162 pmos_rvt
X12 A.2 B.3 \$4.3 VWELL pmos_rvt l=20n nfin=2
* device instance $13 r0 *1 0.081,0.27 pmos_rvt
X13 S.1 CI.4 \$4.4 VWELL pmos_rvt l=20n nfin=2
* device instance $14 r0 *1 0.135,0.27 pmos_rvt
X14 CI.3 \$4.5 S.1 VWELL pmos_rvt l=20n nfin=2
* device instance $15 r0 *1 0.297,0.27 pmos_rvt
X15 CO.0 \$4.6 A.5 VWELL pmos_rvt l=20n nfin=2
* device instance $16 r0 *1 0.351,0.27 pmos_rvt
X16 CI.2 \$5.3 CO.0 VWELL pmos_rvt l=20n nfin=2
* device instance $17 r0 *1 0,0 CPAR
Cp17 VSS VSUB 6.6888e-17
* device instance $18 r0 *1 0,0 CPAR
Cp18 \$4 VSUB 4.7499e-17
* device instance $19 r0 *1 0,0 CPAR
Cp19 \$5 VSUB 5.86934e-17
* device instance $20 r0 *1 0,0 CPAR
Cp20 B VSUB 4.89849e-17
* device instance $21 r0 *1 0,0 CPAR
Cp21 A VSUB 4.02653e-17
* device instance $22 r0 *1 0,0 CPAR
Cp22 VDD VSUB 2.42579e-17
* device instance $23 r0 *1 0,0 CPAR
Cp23 S VSUB 1.96355e-17
* device instance $24 r0 *1 0,0 CPAR
Cp24 CO VSUB 1.18502e-17
* device instance $25 r0 *1 0,0 CPAR
Cp25 CI VSUB 3.82574e-17
* device instance $26 r0 *1 0,0 CPAR
Cp26 \$4 VSS 1.73412e-18
* device instance $27 r0 *1 0,0 CPAR
Cp27 \$5 VSS 4.88229e-18
* device instance $28 r0 *1 0,0 CPAR
Cp28 B VSS 1.02814e-17
* device instance $29 r0 *1 0,0 CPAR
Cp29 A VSS 2.09965e-18
* device instance $30 r0 *1 0,0 CPAR
Cp30 S VSS 2.46156e-18
* device instance $31 r0 *1 0,0 CPAR
Cp31 CO VSS 1.23078e-18
* device instance $32 r0 *1 0,0 CPAR
Cp32 CI VSS 7.43974e-18
* device instance $33 r0 *1 0,0 CPAR
Cp33 \$4 \$5 3.74731e-17
* device instance $34 r0 *1 0,0 CPAR
Cp34 \$4 B 2.59987e-17
* device instance $35 r0 *1 0,0 CPAR
Cp35 \$4 A 2.46743e-17
* device instance $36 r0 *1 0,0 CPAR
Cp36 \$4 VDD 5.33158e-18
* device instance $37 r0 *1 0,0 CPAR
Cp37 \$4 S 1.90878e-17
* device instance $38 r0 *1 0,0 CPAR
Cp38 \$4 CO 1.4329e-17
* device instance $39 r0 *1 0,0 CPAR
Cp39 \$4 CI 1.04919e-17
* device instance $40 r0 *1 0,0 CPAR
Cp40 \$5 B 1.5072e-17
* device instance $41 r0 *1 0,0 CPAR
Cp41 \$5 A 1.99134e-17
* device instance $42 r0 *1 0,0 CPAR
Cp42 \$5 VDD 9.22362e-18
* device instance $43 r0 *1 0,0 CPAR
Cp43 \$5 S 4.85121e-18
* device instance $44 r0 *1 0,0 CPAR
Cp44 \$5 CO 8.37819e-18
* device instance $45 r0 *1 0,0 CPAR
Cp45 \$5 CI 2.72523e-17
* device instance $46 r0 *1 0,0 CPAR
Cp46 A B 3.46179e-17
* device instance $47 r0 *1 0,0 CPAR
Cp47 B VDD 1.94928e-18
* device instance $48 r0 *1 0,0 CPAR
Cp48 B CO 1.00422e-17
* device instance $49 r0 *1 0,0 CPAR
Cp49 B CI 8.26159e-18
* device instance $50 r0 *1 0,0 CPAR
Cp50 A VDD 4.92572e-18
* device instance $51 r0 *1 0,0 CPAR
Cp51 A CO 1.73773e-18
* device instance $52 r0 *1 0,0 CPAR
Cp52 A CI 1.75458e-18
* device instance $53 r0 *1 0,0 CPAR
Cp53 S VDD 1.23078e-18
* device instance $54 r0 *1 0,0 CPAR
Cp54 CO VDD 1.23078e-18
* device instance $55 r0 *1 0,0 CPAR
Cp55 CI VDD 3.36755e-18
* device instance $56 r0 *1 0,0 CPAR
Cp56 CI S 1.03003e-17
* device instance $57 r0 *1 0,0 CPAR
Cp57 CI CO 4.8295e-18
* device instance $58 r0 *1 0,0 CPAR
Cp58 VDD VSS 2.15152e-19
* device instance $59 r0 *1 0,0 CPAR
Cp59 CO S 4.20802e-19
* device instance $60 r0 *1 0,0 RWIRE
Rw60 VSS VSS.1 0.844749
* device instance $61 r0 *1 0,0 RWIRE
Rw61 VSS.1 VSS.4 1.6895
* device instance $62 r0 *1 0,0 RWIRE
Rw62 VSS.4 VSS.2 1.6895
* device instance $63 r0 *1 0,0 RWIRE
Rw63 VSS.2 VSS.6 1.6895
* device instance $64 r0 *1 0,0 RWIRE
Rw64 VSS.6 VSS.3 1.6895
* device instance $65 r0 *1 0,0 RWIRE
Rw65 VSS.3 VSS.5 1.6895
* device instance $66 r0 *1 0,0 RWIRE
Rw66 VSS.5 VSS.7 1.6895
* device instance $67 r0 *1 0,0 RWIRE
Rw67 VSS.7 VSS.8 1.6895
* device instance $68 r0 *1 0,0 RWIRE
Rw68 VSS.1 VSS.2 0.001
* device instance $69 r0 *1 0,0 RWIRE
Rw69 VSS.1 VSS.3 0.001
* device instance $70 r0 *1 0,0 RWIRE
Rw70 VSS.1 VSS.4 0.001
* device instance $71 r0 *1 0,0 RWIRE
Rw71 VSS.1 VSS.5 0.001
* device instance $72 r0 *1 0,0 RWIRE
Rw72 VSS.1 VSS.6 0.001
* device instance $73 r0 *1 0,0 RWIRE
Rw73 VSS.1 VSS.7 0.001
* device instance $74 r0 *1 0,0 RWIRE
Rw74 VSS.1 VSS.8 0.001
* device instance $75 r0 *1 0,0 RWIRE
Rw75 \$4 \$4.7 2.94154
* device instance $76 r0 *1 0,0 RWIRE
Rw76 \$4.1 \$4 7.36592
* device instance $77 r0 *1 0,0 RWIRE
Rw77 \$4 \$4.5 17.2
* device instance $78 r0 *1 0,0 RWIRE
Rw78 \$4.1 \$4.6 17.2
* device instance $79 r0 *1 0,0 RWIRE
Rw79 \$4.7 \$4.2 25.5748
* device instance $80 r0 *1 0,0 RWIRE
Rw80 \$4.1 \$4.3 22.694
* device instance $81 r0 *1 0,0 RWIRE
Rw81 \$4.7 \$4.4 20.883
* device instance $82 r0 *1 0,0 RWIRE
Rw82 \$5.2 \$5 1.40792
* device instance $83 r0 *1 0,0 RWIRE
Rw83 \$5 \$5.1 7.18009
* device instance $84 r0 *1 0,0 RWIRE
Rw84 \$5.4 \$5.3 6.50185
* device instance $85 r0 *1 0,0 RWIRE
Rw85 \$5 \$5.6 20.409
* device instance $86 r0 *1 0,0 RWIRE
Rw86 \$5.6 \$5.4 19.0111
* device instance $87 r0 *1 0,0 RWIRE
Rw87 \$5.6 \$5.5 25.5126
* device instance $88 r0 *1 0,0 RWIRE
Rw88 B.7 B.0 1.06965
* device instance $89 r0 *1 0,0 RWIRE
Rw89 B.6 B.0 3.68296
* device instance $90 r0 *1 0,0 RWIRE
Rw90 B.0 B.3 17.2
* device instance $91 r0 *1 0,0 RWIRE
Rw91 B.7 B 3.41555
* device instance $92 r0 *1 0,0 RWIRE
Rw92 B.4 B 17.2
* device instance $93 r0 *1 0,0 RWIRE
Rw93 B.6 B.1 18.0022
* device instance $94 r0 *1 0,0 RWIRE
Rw94 B.7 B.5 25.903
* device instance $95 r0 *1 0,0 RWIRE
Rw95 B.6 B.2 58.5769
* device instance $96 r0 *1 0,0 RWIRE
Rw96 A.2 A.1 1.12633
* device instance $97 r0 *1 0,0 RWIRE
Rw97 A.1 A.3 3.379
* device instance $98 r0 *1 0,0 RWIRE
Rw98 A.1 A.4 2.36144
* device instance $99 r0 *1 0,0 RWIRE
Rw99 A.2 A 17.2
* device instance $100 r0 *1 0,0 RWIRE
Rw100 A.7 A.4 18.8045
* device instance $101 r0 *1 0,0 RWIRE
Rw101 A.7 A.5 22.22
* device instance $102 r0 *1 0,0 RWIRE
Rw102 A.7 A.0 21.2747
* device instance $103 r0 *1 0,0 RWIRE
Rw103 VDD VDD.1 0.844749
* device instance $104 r0 *1 0,0 RWIRE
Rw104 VDD.1 VDD.2 1.6895
* device instance $105 r0 *1 0,0 RWIRE
Rw105 VDD.2 VDD.3 1.6895
* device instance $106 r0 *1 0,0 RWIRE
Rw106 VDD.3 VDD.4 1.6895
* device instance $107 r0 *1 0,0 RWIRE
Rw107 VDD.4 VDD.5 1.6895
* device instance $108 r0 *1 0,0 RWIRE
Rw108 VDD.5 VDD.6 1.6895
* device instance $109 r0 *1 0,0 RWIRE
Rw109 VDD.6 VDD.7 1.6895
* device instance $110 r0 *1 0,0 RWIRE
Rw110 VDD.7 VDD.8 1.6895
* device instance $111 r0 *1 0,0 RWIRE
Rw111 VDD.1 VDD.2 0.001
* device instance $112 r0 *1 0,0 RWIRE
Rw112 VDD.1 VDD.3 0.001
* device instance $113 r0 *1 0,0 RWIRE
Rw113 VDD.1 VDD.4 0.001
* device instance $114 r0 *1 0,0 RWIRE
Rw114 VDD.1 VDD.5 0.001
* device instance $115 r0 *1 0,0 RWIRE
Rw115 VDD.1 VDD.6 0.001
* device instance $116 r0 *1 0,0 RWIRE
Rw116 VDD.1 VDD.7 0.001
* device instance $117 r0 *1 0,0 RWIRE
Rw117 VDD.1 VDD.8 0.001
* device instance $118 r0 *1 0,0 RWIRE
Rw118 S.0 S 4.2786
* device instance $119 r0 *1 0,0 RWIRE
Rw119 S.0 S.2 17.2
* device instance $120 r0 *1 0,0 RWIRE
Rw120 S.1 S 17.2
* device instance $121 r0 *1 0,0 RWIRE
Rw121 S.0 S.3 21.8918
* device instance $122 r0 *1 0,0 RWIRE
Rw122 CO.0 CO 17.2
* device instance $123 r0 *1 0,0 RWIRE
Rw123 CO CO.1 21.4786
* device instance $124 r0 *1 0,0 RWIRE
Rw124 CI.0 CI.1 2.53425
* device instance $125 r0 *1 0,0 RWIRE
Rw125 CI.3 CI.0 4.15971
* device instance $126 r0 *1 0,0 RWIRE
Rw126 CI.4 CI.0 4.94042
* device instance $127 r0 *1 0,0 RWIRE
Rw127 CI.1 CI.2 6.97554
* device instance $128 r0 *1 0,0 RWIRE
Rw128 CI.2 CI 17.2
.ENDS FA16_RAMESH_2026
