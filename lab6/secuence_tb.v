`timescale 1ns/1ps
module secuence_tb;
reg clk = 0, rst = 1, btn0 = 0, btn1 = 0;
wire led;
secuence uut(.clk(clk), .rst(rst), .btn0(btn0), .btn1(btn1), .led(led));
always #5 clk = ~clk;

task bit_in(input b);
    begin
    if(b) btn1 = 1; else btn0 = 1;
    #2;
    $display("bit=%b state=%b led=%b", b, uut.state, led);
    @(posedge clk); #1;
    btn0 = 0; btn1 = 0;
    repeat(3) @(posedge clk); #1;
    end
endtask

initial begin
    $dumpfile("ondas.vcd"); $dumpvars(0, secuence_tb);
    repeat(2) @(posedge clk); #1 rst = 0;
    // 1011011 -> el LED debe prender 2 veces (solapamiento)
    bit_in(1); bit_in(0); bit_in(1); bit_in(1);
    bit_in(0); bit_in(1); bit_in(1);
    $finish;
end
endmodule
