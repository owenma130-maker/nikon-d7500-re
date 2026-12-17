// ---- requested 0x102FEFCE ----

void FUN_102fefce(undefined4 param_1)

{
  int *piVar1;
  
  piVar1 = DAT_102ff05c;
  if (*DAT_102ff05c != 0) {
    thunk_EXT_FUN_40033366(*DAT_102ff05c,param_1);
  }
                    /* WARNING: Could not recover jumptable at 0x102fefe8. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (**(code **)piVar1[2])(param_1);
  return;
}


// ---- requested 0x102FEE5A ----

int FUN_102fee5a(int param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  int iVar3;
  code *pcVar4;
  int extraout_r3;
  int iVar5;
  int iVar6;
  int iVar7;
  
  iVar2 = DAT_102fefa0;
  iVar1 = DAT_102fef94;
  iVar7 = DAT_102fef98 + 1;
  iVar6 = 0;
  iVar5 = 0;
  do {
    pcVar4 = *(code **)(iVar1 + iVar5 * 4);
    if ((pcVar4 != (code *)0x0) && (iVar3 = (*pcVar4)(param_1,param_2), iVar3 == iVar7)) {
      if (param_1 == iVar2) {
        FUN_102fee46(0);
        iVar3 = extraout_r3;
      }
      iVar6 = iVar3;
    }
    iVar5 = iVar5 + 1;
  } while (iVar5 < 10);
  return iVar6;
}


// ---- requested 0x102FEFFA ----

bool FUN_102feffa(uint param_1,uint *param_2,undefined4 param_3)

{
  undefined4 *puVar1;
  int iVar2;
  
  puVar1 = DAT_102ff05c;
  iVar2 = thunk_EXT_FUN_40033390(*DAT_102ff05c,DAT_102ff05c[1] | param_1,param_2,param_3);
  if (iVar2 == 0) {
    return (bool)2;
  }
  return (*param_2 & puVar1[1]) != 0;
}


