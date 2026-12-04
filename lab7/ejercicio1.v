module ejercicio1(
    input clk,
    input btn,
    input [2:0] codigo,
    input [3:0] numero,
    output reg [3:0] C,
    output reg [4:0] resultado
);

reg btn_ant;
wire pulso = btn & ~btn_ant;

initial begin
    C = 4'b0000;
    resultado = 5'b00000;
    btn_ant = 1'b0;
end

always@(posedge clk)
    begin
    btn_ant <= btn;
    if(pulso)
        begin
        case(codigo)
            3'b001:
                begin
                C <= numero;
                end
            3'b010:
                begin
                resultado <= C + numero;
                end
            default:
                begin
                C <= C;
                end
        endcase
        end
    end

endmodule
