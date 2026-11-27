module secuence(
input clk,
input rst,
input btn0,
input btn1,
output reg led
);

reg [2:0] state;
reg btn0_ant;
reg btn1_ant;

// deteccion de flanco: cada click en el boton cuenta una sola vez
wire pulso0 = btn0 & ~btn0_ant;
wire pulso1 = btn1 & ~btn1_ant;

always@(posedge clk)
    begin
    btn0_ant <= btn0;
    btn1_ant <= btn1;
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
            3'b000:
                begin
                if(pulso1)
                    begin
                    state <= 3'b001;
                    end
                else
                    begin
                    state <= 3'b000;
                    end
                end

            3'b001:
                begin
                if(pulso0)
                    begin
                    state <= 3'b010;
                    end
                else
                    begin
                    state <= 3'b001;
                    end
                end

            3'b010:
                begin
                if(pulso1)
                    begin
                    state <= 3'b011;
                    end
                else if(pulso0)
                    begin
                    state <= 3'b000;
                    end
                else
                    begin
                    state <= 3'b010;
                    end
                end

            3'b011:
                begin
                if(pulso1)
                    begin
                    state <= 3'b100;
                    end
                else if(pulso0)
                    begin
                    state <= 3'b010;
                    end
                else
                    begin
                    state <= 3'b011;
                    end
                end

            3'b100:
                begin
                if(pulso1)
                    begin
                    state <= 3'b001;
                    end
                else if(pulso0)
                    begin
                    state <= 3'b010;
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

always@(*)
    begin
    if(state == 3'b100)
        begin
        led <= 1;
        end
    else
        begin
        led <= 0;
        end
    end

endmodule
