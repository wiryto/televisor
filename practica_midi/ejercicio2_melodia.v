module MELODIA (
input CLK,
output reg [6:0] Nota,
output reg onoff
);

reg [2:0] paso;

initial begin
paso = 0;
Nota = 0;
onoff = 0;
end

always@(posedge CLK)
begin
case(paso)
0: Nota <= 60;
1: Nota <= 62;
2: Nota <= 64;
3: Nota <= 65;
4: Nota <= 67;
5: Nota <= 69;
6: Nota <= 71;
7: Nota <= 72;
endcase
onoff <= 1;
paso <= paso + 1;
end

endmodule
