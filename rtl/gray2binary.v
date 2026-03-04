module gray2binary #(
    parameter WIDTH = 16
) (
    input  [WIDTH-1:0] gray,
    output [WIDTH-1:0] binary
);

  genvar i;
  assign binary[WIDTH-1] = gray[WIDTH-1];
  generate
    for (i = WIDTH - 2; i >= 0; i = i - 1) begin : gray2binary
      assign binary[i] = binary[i+1] ^ gray[i];
    end
  endgenerate

endmodule
