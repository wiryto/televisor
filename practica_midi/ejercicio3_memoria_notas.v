module MEMORIA_NOTAS (
input CLK,
input DO,
input RE,
input MI,
input FA,
input SOL,
input LA,
input SI,
input REPETIR,
output reg [6:0] Nota,
output reg onoff
);

reg [6:0] memoria [0:7];
reg [2:0] leer;
reg tocando;
reg antes;

initial begin
Nota = 0;
onoff = 0;
leer = 0;
tocando = 0;
antes = 0;
memoria[0] = 0;
memoria[1] = 0;
memoria[2] = 0;
memoria[3] = 0;
memoria[4] = 0;
memoria[5] = 0;
memoria[6] = 0;
memoria[7] = 0;
end

always@(posedge CLK)
begin
if(tocando)
begin
Nota <= memoria[leer];
onoff <= 1;
leer <= leer + 1;
if(leer == 7)
begin
tocando <= 0;
end
end
else if(REPETIR)
begin
tocando <= 1;
leer <= 0;
onoff <= 0;
end
else if(DO)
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

always@(posedge CLK)
begin
if(onoff == 1 && antes == 0 && tocando == 0)
begin
memoria[0] <= memoria[1];
memoria[1] <= memoria[2];
memoria[2] <= memoria[3];
memoria[3] <= memoria[4];
memoria[4] <= memoria[5];
memoria[5] <= memoria[6];
memoria[6] <= memoria[7];
memoria[7] <= Nota;
end
antes <= onoff;
end

endmodule
