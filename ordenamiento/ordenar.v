module ordenar(
    input [5:0] N0,
    input [5:0] N1,
    input [5:0] N2,
    input [5:0] N3,
    input [5:0] N4,
    input [5:0] N5,
    input [5:0] N6,
    input [5:0] N7,
    input [2:0] ADDR,
    output reg [5:0] STORAGE
);

reg [5:0] orden [0:7];
reg [5:0] temp;
integer i;
integer j;

always@(N0 or N1 or N2 or N3 or N4 or N5 or N6 or N7)
    begin
    orden[0] = N0;
    orden[1] = N1;
    orden[2] = N2;
    orden[3] = N3;
    orden[4] = N4;
    orden[5] = N5;
    orden[6] = N6;
    orden[7] = N7;

    for(i = 0; i < 7; i = i + 1)
        begin
        for(j = 0; j < 7 - i; j = j + 1)
            begin
            if(orden[j] < orden[j+1])
                begin
                temp = orden[j];
                orden[j] = orden[j+1];
                orden[j+1] = temp;
                end
            end
        end
    end

always@(*)
    begin
    case(ADDR)
        3'b000: STORAGE = orden[0];
        3'b001: STORAGE = orden[1];
        3'b010: STORAGE = orden[2];
        3'b011: STORAGE = orden[3];
        3'b100: STORAGE = orden[4];
        3'b101: STORAGE = orden[5];
        3'b110: STORAGE = orden[6];
        3'b111: STORAGE = orden[7];
        default: STORAGE = 6'd0;
    endcase
    end

endmodule
