module ejercicio2(
    input clk,
    input btn,
    input [6:0] instruccion,
    output led3,
    output led2,
    output led1,
    output led0,
    output reg [3:0] A
);

wire [2:0] operacion = instruccion[6:4];
wire [3:0] dato = instruccion[3:0];

reg [3:0] salida;
reg btn_ant;
wire pulso = btn & ~btn_ant;

initial begin
    A = 4'b0000;
    salida = 4'b0000;
    btn_ant = 1'b0;
end

always@(posedge clk)
    begin
    btn_ant <= btn;
    if(pulso)
        begin
        case(operacion)
            3'b001:
                begin
                A <= dato;
                end
            3'b010:
                begin
                A <= A + dato;
                end
            3'b011:
                begin
                salida <= A;
                end
            default:
                begin
                A <= A;
                end
        endcase
        end
    end

assign led3 = salida[3];
assign led2 = salida[2];
assign led1 = salida[1];
assign led0 = salida[0];

endmodule
