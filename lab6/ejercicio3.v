module ejercicio3(
    input clk,
    input rst,
    input [3:0] sw,
    input btn,
    output led_verde,
    output led_rojo,
    output reg [2:0] state
);

// codigo de la cerradura (3 digitos de 4 bits)
parameter D1 = 4'd3;
parameter D2 = 4'd5;
parameter D3 = 4'd9;

reg btn_ant;

// deteccion de flanco: cada click en el boton cuenta una sola vez
wire pulso = btn & ~btn_ant;

initial begin
    state = 3'b000;
    btn_ant = 0;
end

always@(posedge clk)
    begin
    btn_ant <= btn;
    end

always@(posedge clk)
    begin
    if(rst)
        begin
        state <= 3'b000;
        end
    else
        begin
        case(state)
            // INICIO
            3'b000:
                begin
                if(pulso)
                    begin
                    if(sw == D1)
                        begin
                        state <= 3'b001;
                        end
                    else
                        begin
                        state <= 3'b100;
                        end
                    end
                else
                    begin
                    state <= 3'b000;
                    end
                end

            // DIGITO1 (primer digito correcto)
            3'b001:
                begin
                if(pulso)
                    begin
                    if(sw == D2)
                        begin
                        state <= 3'b010;
                        end
                    else
                        begin
                        state <= 3'b100;
                        end
                    end
                else
                    begin
                    state <= 3'b001;
                    end
                end

            // DIGITO2 (segundo digito correcto)
            3'b010:
                begin
                if(pulso)
                    begin
                    if(sw == D3)
                        begin
                        state <= 3'b011;
                        end
                    else
                        begin
                        state <= 3'b100;
                        end
                    end
                else
                    begin
                    state <= 3'b010;
                    end
                end

            // ABIERTO
            3'b011:
                begin
                if(pulso)
                    begin
                    state <= 3'b000;
                    end
                else
                    begin
                    state <= 3'b011;
                    end
                end

            // ERROR
            3'b100:
                begin
                if(pulso)
                    begin
                    state <= 3'b000;
                    end
                else
                    begin
                    state <= 3'b100;
                    end
                end

            default:
                begin
                state <= 3'b000;
                end
        endcase
        end
    end

assign led_verde = (state == 3'b011);
assign led_rojo  = (state == 3'b100);

endmodule
