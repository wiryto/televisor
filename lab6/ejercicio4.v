module ejercicio4(
    input clk,
    input rst,
    input btn1,
    input btn2,
    output reg led_producto,
    output reg led_cambio,
    output reg [2:0] state
);

reg btn1_ant;
reg btn2_ant;

wire moneda1 = btn1 & ~btn1_ant & ~btn2;
wire moneda2 = btn2 & ~btn2_ant & ~btn1;

initial begin
    state = 3'b000;
    btn1_ant = 0;
    btn2_ant = 0;
    led_producto = 0;
    led_cambio = 0;
end

always@(posedge clk)
    begin
    btn1_ant <= btn1;
    btn2_ant <= btn2;
    end

always@(posedge clk)
    begin
    if(rst)
        begin
        state <= 3'b000;
        led_producto <= 0;
        led_cambio <= 0;
        end
    else
        begin
        case(state)
            3'b000:
                begin
                if(moneda1)
                    begin
                    state <= 3'b001;
                    led_producto <= 0;
                    led_cambio <= 0;
                    end
                else if(moneda2)
                    begin
                    state <= 3'b010;
                    led_producto <= 0;
                    led_cambio <= 0;
                    end
                else
                    begin
                    state <= 3'b000;
                    end
                end

            3'b001:
                begin
                if(moneda1)
                    begin
                    state <= 3'b010;
                    end
                else if(moneda2)
                    begin
                    state <= 3'b000;
                    led_producto <= 1;
                    led_cambio <= 0;
                    end
                else
                    begin
                    state <= 3'b001;
                    end
                end

            3'b010:
                begin
                if(moneda1)
                    begin
                    state <= 3'b000;
                    led_producto <= 1;
                    led_cambio <= 0;
                    end
                else if(moneda2)
                    begin
                    state <= 3'b000;
                    led_producto <= 1;
                    led_cambio <= 1;
                    end
                else
                    begin
                    state <= 3'b010;
                    end
                end

            default:
                begin
                state <= 3'b000;
                end
        endcase
        end
    end

endmodule
