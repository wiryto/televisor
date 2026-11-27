module ejercicio2(
    input clk,
    input rst,
    input btn,
    output led_verde,
    output led_amarillo,
    output led_rojo,
    output reg [2:0] state
);

// tiempos de cada estado (en segundos)
parameter T_VERDE    = 5;
parameter T_AMARILLO = 2;
parameter T_ROJO     = 5;

// ciclos de reloj que dura 1 segundo
// simulador: 1 (cada ciclo de clk = 1 segundo)
// FPGA de 100 MHz: 100000000
parameter CICLOS_SEG = 1;

reg [31:0] contador;

initial begin
    state = 3'b000;
    contador = 0;
end

always@(posedge clk)
    begin
    if(rst)
        begin
        state <= 3'b000;
        contador <= 0;
        end
    else
        begin
        case(state)
            // VERDE
            3'b000:
                begin
                if(btn)
                    begin
                    state <= 3'b001;
                    contador <= 0;
                    end
                else if(contador == T_VERDE*CICLOS_SEG - 1)
                    begin
                    state <= 3'b001;
                    contador <= 0;
                    end
                else
                    begin
                    state <= 3'b000;
                    contador <= contador + 1;
                    end
                end

            // AMARILLO
            3'b001:
                begin
                if(contador == T_AMARILLO*CICLOS_SEG - 1)
                    begin
                    state <= 3'b010;
                    contador <= 0;
                    end
                else
                    begin
                    state <= 3'b001;
                    contador <= contador + 1;
                    end
                end

            // ROJO
            3'b010:
                begin
                if(contador == T_ROJO*CICLOS_SEG - 1)
                    begin
                    state <= 3'b000;
                    contador <= 0;
                    end
                else
                    begin
                    state <= 3'b010;
                    contador <= contador + 1;
                    end
                end

            default:
                begin
                state <= 3'b000;
                contador <= 0;
                end
        endcase
        end
    end

assign led_verde    = (state == 3'b000);
assign led_amarillo = (state == 3'b001);
assign led_rojo     = (state == 3'b010);

endmodule
