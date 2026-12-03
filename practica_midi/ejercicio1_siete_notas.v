module SIETE_NOTAS (
input CLK,
input DO,
input RE,
input MI,
input FA,
input SOL,
input LA,
input SI,
output reg [6:0] Nota,
output reg onoff
);

initial begin
Nota = 0;
onoff = 0;
end

always@(posedge CLK)
begin
if(DO)
begin
Nota <= 60;
onoff <= 1;
end
else if(RE)
begin
Nota <= 62;
onoff <= 1;
end
else if(MI)
begin
Nota <= 64;
onoff <= 1;
end
else if(FA)
begin
Nota <= 65;
onoff <= 1;
end
else if(SOL)
begin
Nota <= 67;
onoff <= 1;
end
else if(LA)
begin
Nota <= 69;
onoff <= 1;
end
else if(SI)
begin
Nota <= 71;
onoff <= 1;
end
else
begin
onoff <= 0;
end
end

endmodule
