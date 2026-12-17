// ---- 0x1034A6A0 : creating function ----
// ---- requested 0x1034A6A0 ----

uint FUN_1034a6a0(int param_1)

{
  if (param_1 == 0x80) {
    return 0;
  }
  return param_1 + 0x80U & 0xff;
}


// ---- 0x1034A6AE : creating function ----
// ---- requested 0x1034A6AE ----

uint FUN_1034a6ae(int param_1)

{
  if (param_1 == 0x80) {
    return 0;
  }
  return param_1 * 4 + 0x80U & 0xff;
}


