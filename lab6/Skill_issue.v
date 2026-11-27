module secuence(
input clk,
input rst,
input btn0,
input btn1,
output reg led
);

reg [2:0] state;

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
                if(btn1)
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
                if(btn0)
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
                if(btn1)
                    begin
                    state <= 3'b011;
                    end
                else if(btn0)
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
                if(btn1)
                    begin
                    state <= 3'b100;
                    end
                else if(btn0)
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
                if(btn1)
                    begin
                    state <= 3'b001;
                    end
                else if(btn0)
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

always@(posedge clk)
    begin
    if(rst)
        begin
        led <= 0;
        end
    else if(state == 3'b100)
        begin
        led <= 1;
        end
    else
        begin
        led <= 0;
        end
    end

endmodule
