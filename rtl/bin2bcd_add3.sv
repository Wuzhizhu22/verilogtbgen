module bin2bcd_add3 #(
    parameter W = 12
) (
    input        [              W-1 : 0] i_data_bin,  // binary
    output logic [W+(W-4)/3+(4-W%4) : 0] o_data_bcd   // bcd 
);
  integer i, j;
  logic [W+(W-4)/3 : 0] w_data_bcd;
  always_comb begin
    w_data_bcd        = 0;  // 初始化 bcd 为全零
    w_data_bcd[W-1:0] = i_data_bin;  //将输入二进制赋值到 bcd 的低位
    for (i = 0; i <= W - 4; i = i + 1) begin  //总共W-3层满5加3比较
      for (j = 0; j <= i / 3; j = j + 1) begin  //从第W-i-3位（最低位）开始，每四位一次大4加3操作，不足四位保持原值
        w_data_bcd[W-i-3+4*j+:4] = (w_data_bcd[W-i-3+4*j+:4] > 4) ? w_data_bcd[W-i-3+4*j+:4] + 4'd3 : w_data_bcd[W-i-3+4*j+:4];
      end
    end
  end
  assign o_data_bcd = {{(4 - W % 4) {1'b0}}, w_data_bcd};
endmodule
