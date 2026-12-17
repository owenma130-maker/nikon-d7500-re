// ---- 0x1034AE8E : creating function ----
// ---- requested 0x1034AE8E ----

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_1034ae8e(undefined2 *param_1)

{
  int iVar1;
  
  iVar1 = _DAT_1034af00;
  *param_1 = *(undefined2 *)(_DAT_1034af00 + 4);
  param_1[1] = *(undefined2 *)(iVar1 + 6);
  return;
}


// ---- 0x1034AE76 : creating function ----
// ---- requested 0x1034AE76 ----

uint FUN_1034ae76(int param_1)

{
  if ((param_1 == 0xff) || (param_1 == 1)) {
    return 0;
  }
  if (param_1 == 0) {
    return 0x80;
  }
  return param_1 - 0x80U & 0xff;
}


// ---- 0x1034AF14 : creating function ----
// ---- requested 0x1034AF14 ----

uint FUN_1034af14(int *param_1)

{
  uint uVar1;
  
  uVar1 = 0;
  if (*param_1 != 0) {
    uVar1 = 0x80;
  }
  if (param_1[1] != 0) {
    uVar1 = uVar1 | 1;
  }
  return uVar1;
}


// ---- 0x1034ACBE : creating function ----
// ---- requested 0x1034ACBE ----

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined8 FUN_1034acbe(int param_1,int param_2,uint param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  undefined1 uVar3;
  char *pcVar4;
  int iVar5;
  int iVar6;
  undefined4 uVar7;
  int iVar8;
  undefined4 uVar9;
  int iVar10;
  int iStack_30;
  undefined4 uStack_2c;
  undefined4 uStack_28;
  
  uStack_2c = param_3;
  uStack_28 = param_4;
  pcVar4 = (char *)FUN_1021c7c0();
  FUN_1034ae8e(&uStack_2c);
  if (param_1 == 1) {
    iVar8 = 0x1f;
    iVar5 = 0x20;
  }
  else {
    iVar8 = 0x1e;
    iVar5 = 0x1f;
  }
  iStack_30 = param_2;
  if (*pcVar4 == '\0') {
    func_0x102a1290((int)(short)uStack_2c,pcVar4 + 3,0);
    uVar7 = 1;
  }
  else {
    FUN_102a0884((int)(short)uStack_2c,_DAT_1034af04);
    iVar2 = _DAT_1034af08;
    iVar1 = _DAT_1034af04;
    if (*(char *)(_DAT_1034af08 + (uStack_2c >> 0x10 & 0xff)) == '\x03') {
      func_0x1034abb6(pcVar4,_DAT_1034af04);
    }
    else {
      iVar10 = (int)(short)uStack_2c;
      iVar6 = FUN_10272790(_DAT_1034af04 + 0x1d,_DAT_1034af04 + 0x2b,0xe);
      if (iVar6 == 0) {
        *(undefined1 *)(iVar1 + 0x1c) = 0;
      }
      else {
        iVar6 = func_0x10349f6e(iVar10,iVar1);
        if (iVar6 == 0) {
          uVar3 = 2;
        }
        else {
          uVar3 = 1;
        }
        *(undefined1 *)(iVar1 + 0x1c) = uVar3;
      }
    }
    func_0x10349ef2(*pcVar4,(int)uStack_2c._3_1_,&uStack_28);
    uVar7 = FUN_102a0592((int)(short)uStack_28);
    if (*(short *)(_DAT_1034af04 + 0x48) == 0x2cf) {
      func_0x1034ab36(pcVar4,_DAT_1034af04,uVar7);
      pcVar4[iVar8] = '\0';
    }
    else {
      uVar9 = 0;
      if (*(int *)(_DAT_1034af04 + 0x18) == 0) {
        uVar9 = func_0x1034aa6e(pcVar4,_DAT_1034af04,uVar7);
      }
      else {
        func_0x1034ab00(pcVar4,_DAT_1034af04);
      }
      func_0x1034a9e2(pcVar4,_DAT_1034af04,uVar7,uVar9);
      iStack_30 = param_1;
    }
    if (*(char *)(iVar2 + (uStack_2c >> 0x10 & 0xff)) == '\x03') {
      if (pcVar4[iVar8] == '\x01') {
        func_0x1034a9b2(pcVar4,_DAT_1034af04,param_1);
        func_0x102a1408((int)(short)uStack_2c,pcVar4 + iVar5,0);
      }
      func_0x102a1290((int)(short)uStack_2c,pcVar4 + 3,0);
    }
    uVar7 = FUN_102a0ece((int)(short)uStack_2c,_DAT_1034af04,0);
  }
  return CONCAT44(iStack_30,uVar7);
}


// ---- 0x1034ABDE : creating function ----
// ---- requested 0x1034ABDE ----

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_1034abde(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined1 *puVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 uVar5;
  undefined4 uStack_24;
  undefined4 uStack_20;
  
  uStack_24 = param_3;
  uStack_20 = param_4;
  puVar1 = (undefined1 *)FUN_1021c7c0();
  if (param_1 == 1) {
    iVar4 = 0x1f;
    iVar2 = 0x20;
  }
  else {
    iVar4 = 0x1e;
    iVar2 = 0x1f;
  }
  FUN_1034ae8e(&uStack_24);
  func_0x10349ef2(*puVar1,(int)uStack_24._3_1_,&uStack_20);
  FUN_102a0884((int)(short)uStack_20,_DAT_1034af04);
  func_0x1034abb6(puVar1,_DAT_1034af04);
  uVar3 = FUN_102a0592((int)(short)uStack_20);
  if (*(short *)(_DAT_1034af04 + 0x48) == 0x2cf) {
    func_0x1034ab36(puVar1,_DAT_1034af04,uVar3);
    puVar1[iVar4] = 0;
  }
  else {
    uVar5 = 0;
    if (puVar1[1] == '\x01') {
      func_0x1034ab00(puVar1,_DAT_1034af04);
    }
    else {
      uVar5 = func_0x1034aa6e(puVar1,_DAT_1034af04,uVar3);
    }
    func_0x1034a9e2(puVar1,_DAT_1034af04,uVar3,uVar5,param_1);
  }
  if (puVar1[iVar4] == '\x01') {
    func_0x1034a9b2(puVar1,_DAT_1034af04,param_1);
  }
  else {
    FUN_1029f87c(puVar1 + iVar2,0x242);
  }
  func_0x102a3cee((int)(short)uStack_24,puVar1 + iVar2,0);
  FUN_102368d4(_DAT_1034af04 + 0x2b,_DAT_1034af04 + 0x1d,0xe);
  func_0x102a3c72((int)(short)uStack_24,_DAT_1034af04,0);
  return;
}


// ---- 0x102A3CB0 : creating function ----
// ---- requested 0x102A3CB0 ----

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_102a3cb0(int param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  undefined4 extraout_r3;
  undefined4 unaff_r4;
  undefined4 unaff_lr;
  
  iVar1 = _DAT_102a3dac;
  *(undefined4 *)(_DAT_102a3dac + 0x18) = 1;
  iVar2 = FUN_102a0ece(param_1,0,param_2);
  if (*(int *)(iVar1 + 0x18) != 0) {
    *(undefined4 *)(iVar1 + 0x18) = 0;
  }
  if ((iVar2 != 1) || (8 < param_1 - 0xcU)) {
    return;
  }
  iVar2 = (int)(short)((short)param_1 + 0x191);
  FUN_102a0be6(iVar2,0,param_2,extraout_r3,unaff_r4,unaff_lr);
  iVar1 = FUN_102a0e58(iVar2);
  if (iVar1 != 0) {
    if (iVar2 < 0x15) {
      FUN_102a079a();
      return;
    }
    if (iVar2 - 0x32U < 0x15) {
      FUN_102a06cc();
      return;
    }
    if (iVar2 - 0x191U < 0x15) {
      FUN_102a060e();
      return;
    }
  }
  return;
}


// ---- requested 0x102A0592 ----

undefined4 FUN_102a0592(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  int local_10;
  
  uVar2 = 0;
  local_10 = 0;
  iVar1 = FUN_102a0440(param_1,&local_10,0,0);
  if (local_10 != 0) {
    uVar2 = *(undefined4 *)(iVar1 + 0x4c);
  }
  return uVar2;
}


// ---- requested 0x102A0884 ----

undefined4 FUN_102a0884(undefined4 param_1,undefined4 param_2)

{
  undefined4 local_8;
  
  local_8 = 0;
  FUN_102a0440(param_1,&local_8,0,param_2);
  return local_8;
}


// ---- requested 0x1021C974 ----

undefined4 FUN_1021c974(undefined4 param_1,int param_2,int param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  int extraout_r12;
  
  iVar2 = *(int *)(DAT_1021cb50 + 4);
  if (param_2 == iVar2 + 0xc) {
    thunk_FUN_1029c524();
    FUN_1021c842(param_1,param_3 + 0xc,iVar2);
    *(int *)(extraout_r12 + 0xc) = param_3 + 0xc;
    *(int *)(extraout_r12 + 0x10) = iVar2;
    *(undefined1 *)(extraout_r12 + 8) = 1;
    thunk_FUN_1029c540(extraout_r12);
    FUN_102fefce(0xc00);
    FUN_102c61fe();
    uVar1 = FUN_1021c7fe(param_4);
    return uVar1;
  }
  return 0;
}


// ---- requested 0x1021C8DE ----

void FUN_1021c8de(int param_1,int param_2,uint param_3,int param_4,int param_5)

{
  int *piVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  
  piVar1 = (int *)thunk_FUN_1029c5c8();
  if ((param_2 != 0x2001) && (iVar2 = FUN_1017bf94(), iVar2 != 0)) {
    FUN_102feec2(DAT_1021cb54,0);
  }
  if (param_5 == 1) {
LAB_1021c966:
    FUN_102fefce(0xc00);
    FUN_102c6216();
    return;
  }
  if (param_5 == 2) {
    FUN_102fefce(0x40000);
    iVar2 = FUN_1021c852(param_1,0,0,5000);
    if (iVar2 == 0) goto LAB_1021c966;
  }
  *piVar1 = param_3 * 4 + 0xc;
  *(undefined2 *)(piVar1 + 1) = 3;
  *(short *)((int)piVar1 + 6) = (short)param_2;
  piVar1[2] = *(int *)(param_1 + 8);
  uVar3 = 0;
  if (param_3 != 0) {
    do {
      uVar4 = uVar3 + 1;
      piVar1[uVar3 + 3] = *(int *)(param_4 + uVar3 * 4);
      if (param_3 <= uVar4) break;
      uVar3 = uVar4;
    } while (uVar4 < 5);
  }
  FUN_102fefce(0xc00);
                    /* WARNING: Could not recover jumptable at 0x101892fc. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (**(code **)(*DAT_102c62b8 + 0xc))();
  return;
}


// ---- requested 0x1021C7C0 ----

int FUN_1021c7c0(void)

{
  return *(int *)(DAT_1021cb50 + 4) + 0xc;
}


// ---- requested 0x1029F87C ----

undefined4 * FUN_1029f87c(undefined4 *param_1,uint param_2)

{
  undefined4 *puVar1;
  undefined4 *puVar2;
  undefined1 *puVar3;
  uint uVar4;
  int iVar5;
  bool bVar6;
  
  if (param_2 < 4) {
    if ((param_2 & 2) != 0) {
      puVar3 = (undefined1 *)((int)param_1 + 1);
      *(undefined1 *)param_1 = 0;
      param_1 = (undefined4 *)((int)param_1 + 2);
      *puVar3 = 0;
    }
    puVar2 = param_1;
    if ((int)(param_2 << 0x1f) < 0) {
      puVar2 = (undefined4 *)((int)param_1 + 1);
      *(undefined1 *)param_1 = 0;
    }
    return puVar2;
  }
  if (((uint)param_1 & 3) != 0) {
    iVar5 = 4 - ((uint)param_1 & 3);
    puVar2 = param_1;
    if (iVar5 != 2) {
      puVar2 = (undefined4 *)((int)param_1 + 1);
      *(undefined1 *)param_1 = 0;
    }
    param_1 = puVar2;
    if (1 < iVar5) {
      param_1 = (undefined4 *)((int)puVar2 + 2);
      *(undefined2 *)puVar2 = 0;
    }
    param_2 = param_2 - iVar5;
  }
  bVar6 = 0x1f < param_2;
  param_2 = param_2 - 0x20;
  do {
    if (bVar6) {
      *param_1 = 0;
      param_1[1] = 0;
      param_1[2] = 0;
      param_1[3] = 0;
      param_1[4] = 0;
      param_1[5] = 0;
      param_1[6] = 0;
      param_1[7] = 0;
      param_1 = param_1 + 8;
      bVar6 = 0x1f < param_2;
      param_2 = param_2 - 0x20;
    }
  } while (bVar6);
  if ((param_2 & 0x10) != 0) {
    *param_1 = 0;
    param_1[1] = 0;
    param_1[2] = 0;
    param_1[3] = 0;
    param_1 = param_1 + 4;
  }
  if ((int)(param_2 << 0x1c) < 0) {
    *param_1 = 0;
    param_1[1] = 0;
    param_1 = param_1 + 2;
  }
  uVar4 = param_2 << 0x1e;
  puVar2 = param_1;
  if ((param_2 & 4) != 0) {
    puVar2 = param_1 + 1;
    *param_1 = 0;
  }
  if (uVar4 == 0) {
    return puVar2;
  }
  puVar1 = puVar2;
  if ((int)uVar4 < 0) {
    puVar1 = (undefined4 *)((int)puVar2 + 2);
    *(undefined2 *)puVar2 = 0;
  }
  puVar2 = puVar1;
  if ((uVar4 & 0x40000000) != 0) {
    puVar2 = (undefined4 *)((int)puVar1 + 1);
    *(undefined1 *)puVar1 = 0;
  }
  return puVar2;
}


// ---- requested 0x10381F50 ----

uint * FUN_10381f50(uint *param_1,uint *param_2,int param_3)

{
  uint *puVar1;
  uint *puVar2;
  int iVar3;
  uint uVar4;
  
  iVar3 = DAT_10381fb8;
  puVar1 = param_1;
  if (((uint)param_1 & 3) == 0 && ((uint)param_2 & 3) == 0) {
    while (3 < param_3) {
      uVar4 = *param_2;
      if ((uVar4 - iVar3 & ~uVar4 & iVar3 << 7) != 0) break;
      *puVar1 = uVar4;
      puVar1 = puVar1 + 1;
      param_2 = param_2 + 1;
      param_3 = param_3 + -4;
    }
  }
  do {
    iVar3 = param_3 + -1;
    if (param_3 < 1) {
      return param_1;
    }
    uVar4 = *param_2;
    puVar2 = (uint *)((int)puVar1 + 1);
    *(char *)puVar1 = (char)uVar4;
    puVar1 = puVar2;
    param_2 = (uint *)((int)param_2 + 1);
    param_3 = iVar3;
  } while ((char)uVar4 != '\0');
  FUN_1029f87c(puVar2,iVar3);
  return param_1;
}


// ---- requested 0x1023686C ----

undefined8 FUN_1023686c(undefined4 *param_1,byte *param_2,uint param_3,undefined4 param_4)

{
  uint uVar1;
  undefined4 *puVar2;
  undefined4 *puVar3;
  byte *pbVar4;
  byte *pbVar5;
  undefined2 uVar6;
  undefined4 uVar7;
  undefined4 uVar8;
  undefined4 uVar9;
  bool bVar10;
  bool bVar11;
  
  while (uVar1 = param_3 - 0x20, 0x1f < param_3) {
    uVar7 = *(undefined4 *)(param_2 + 4);
    uVar8 = *(undefined4 *)(param_2 + 8);
    uVar9 = *(undefined4 *)(param_2 + 0xc);
    *param_1 = *(undefined4 *)param_2;
    param_1[1] = uVar7;
    param_1[2] = uVar8;
    param_1[3] = uVar9;
    param_4 = *(undefined4 *)(param_2 + 0x10);
    uVar7 = *(undefined4 *)(param_2 + 0x14);
    uVar8 = *(undefined4 *)(param_2 + 0x18);
    uVar9 = *(undefined4 *)(param_2 + 0x1c);
    param_2 = param_2 + 0x20;
    param_1[4] = param_4;
    param_1[5] = uVar7;
    param_1[6] = uVar8;
    param_1[7] = uVar9;
    param_1 = param_1 + 8;
    param_3 = uVar1;
  }
  if ((bool)((byte)(uVar1 >> 4) & 1)) {
    param_4 = *(undefined4 *)param_2;
    uVar7 = *(undefined4 *)(param_2 + 4);
    uVar8 = *(undefined4 *)(param_2 + 8);
    uVar9 = *(undefined4 *)(param_2 + 0xc);
    param_2 = param_2 + 0x10;
    *param_1 = param_4;
    param_1[1] = uVar7;
    param_1[2] = uVar8;
    param_1[3] = uVar9;
    param_1 = param_1 + 4;
  }
  if ((int)(param_3 << 0x1c) < 0) {
    param_4 = *(undefined4 *)param_2;
    uVar7 = *(undefined4 *)(param_2 + 4);
    param_2 = param_2 + 8;
    *param_1 = param_4;
    param_1[1] = uVar7;
    param_1 = param_1 + 2;
  }
  puVar3 = param_1;
  pbVar4 = param_2;
  if ((bool)((byte)(uVar1 >> 2) & 1)) {
    pbVar4 = param_2 + 4;
    param_4 = *(undefined4 *)param_2;
    puVar3 = param_1 + 1;
    *param_1 = param_4;
  }
  uVar6 = (undefined2)param_4;
  if ((uVar1 & 3) == 0) {
    return CONCAT44(pbVar4,puVar3);
  }
  bVar11 = (bool)((byte)(uVar1 >> 1) & 1);
  param_3 = param_3 << 0x1f;
  bVar10 = (int)param_3 < 0;
  pbVar5 = pbVar4;
  if (bVar11) {
    pbVar5 = pbVar4 + 2;
    uVar6 = *(undefined2 *)pbVar4;
  }
  pbVar4 = pbVar5;
  if (bVar10) {
    pbVar4 = pbVar5 + 1;
    param_3 = (uint)*pbVar5;
  }
  puVar2 = puVar3;
  if (bVar11) {
    puVar2 = (undefined4 *)((int)puVar3 + 2);
    *(undefined2 *)puVar3 = uVar6;
  }
  puVar3 = puVar2;
  if (bVar10) {
    puVar3 = (undefined4 *)((int)puVar2 + 1);
    *(char *)puVar2 = (char)param_3;
  }
  return CONCAT44(pbVar4,puVar3);
}


// ---- requested 0x102368D4 ----

undefined8 FUN_102368d4(uint *param_1,uint *param_2,uint param_3,byte param_4)

{
  uint *puVar1;
  uint *puVar2;
  uint *puVar3;
  byte *pbVar4;
  byte bVar5;
  undefined2 uVar6;
  byte in_r12;
  uint uVar7;
  uint uVar8;
  uint uVar9;
  uint uVar10;
  uint uVar11;
  bool bVar12;
  bool bVar13;
  
  if (3 < param_3) {
    uVar8 = (uint)param_1 & 3;
    puVar3 = param_1;
    uVar9 = uVar8;
    if (uVar8 != 0) {
      bVar5 = (byte)*param_2;
      puVar3 = (uint *)((int)param_2 + 1);
      if (uVar8 < 3) {
        puVar3 = (uint *)((int)param_2 + 2);
        uVar9 = (uint)*(byte *)((int)param_2 + 1);
      }
      *(byte *)param_1 = bVar5;
      param_2 = puVar3;
      if (uVar8 < 2) {
        param_2 = (uint *)((int)puVar3 + 1);
        bVar5 = (byte)*puVar3;
      }
      puVar2 = (uint *)((int)param_1 + 1);
      if (uVar8 < 3) {
        puVar2 = (uint *)((int)param_1 + 2);
        *(byte *)((int)param_1 + 1) = (byte)uVar9;
      }
      param_3 = (param_3 + uVar8) - 4;
      puVar3 = puVar2;
      if (uVar8 < 2) {
        puVar3 = (uint *)((int)puVar2 + 1);
        *(byte *)puVar2 = bVar5;
      }
    }
    uVar8 = (uint)param_2 & 3;
    if (uVar8 == 0) {
      uVar9 = 0;
      while (uVar8 = param_3 - 0x20, 0x1f < param_3) {
        uVar9 = param_2[1];
        uVar7 = param_2[2];
        uVar10 = param_2[3];
        *puVar3 = *param_2;
        puVar3[1] = uVar9;
        puVar3[2] = uVar7;
        puVar3[3] = uVar10;
        uVar9 = param_2[4];
        uVar7 = param_2[5];
        uVar10 = param_2[6];
        uVar11 = param_2[7];
        param_2 = param_2 + 8;
        puVar3[4] = uVar9;
        puVar3[5] = uVar7;
        puVar3[6] = uVar10;
        puVar3[7] = uVar11;
        puVar3 = puVar3 + 8;
        param_3 = uVar8;
      }
      if ((bool)((byte)(uVar8 >> 4) & 1)) {
        uVar9 = *param_2;
        uVar7 = param_2[1];
        uVar10 = param_2[2];
        uVar11 = param_2[3];
        param_2 = param_2 + 4;
        *puVar3 = uVar9;
        puVar3[1] = uVar7;
        puVar3[2] = uVar10;
        puVar3[3] = uVar11;
        puVar3 = puVar3 + 4;
      }
      if ((int)(param_3 << 0x1c) < 0) {
        uVar9 = *param_2;
        uVar7 = param_2[1];
        param_2 = param_2 + 2;
        *puVar3 = uVar9;
        puVar3[1] = uVar7;
        puVar3 = puVar3 + 2;
      }
      puVar1 = puVar3;
      puVar2 = param_2;
      if ((bool)((byte)(uVar8 >> 2) & 1)) {
        puVar2 = param_2 + 1;
        uVar9 = *param_2;
        puVar1 = puVar3 + 1;
        *puVar3 = uVar9;
      }
      uVar6 = (undefined2)uVar9;
      if ((uVar8 & 3) == 0) {
        return CONCAT44(puVar2,puVar1);
      }
      bVar13 = (bool)((byte)(uVar8 >> 1) & 1);
      param_3 = param_3 << 0x1f;
      bVar12 = (int)param_3 < 0;
      puVar3 = puVar2;
      if (bVar13) {
        puVar3 = (uint *)((int)puVar2 + 2);
        uVar6 = (undefined2)*puVar2;
      }
      puVar2 = puVar3;
      if (bVar12) {
        puVar2 = (uint *)((int)puVar3 + 1);
        param_3 = (uint)(byte)*puVar3;
      }
      puVar3 = puVar1;
      if (bVar13) {
        puVar3 = (uint *)((int)puVar1 + 2);
        *(undefined2 *)puVar1 = uVar6;
      }
      puVar1 = puVar3;
      if (bVar12) {
        puVar1 = (uint *)((int)puVar3 + 1);
        *(byte *)puVar3 = (byte)param_3;
      }
      return CONCAT44(puVar2,puVar1);
    }
    while( true ) {
      in_r12 = (byte)uVar9;
      if (param_3 < 8) break;
      puVar2 = param_2 + 1;
      uVar8 = *param_2;
      param_2 = param_2 + 2;
      uVar9 = *puVar2;
      *puVar3 = uVar8;
      puVar3[1] = uVar9;
      puVar3 = puVar3 + 2;
      param_3 = param_3 - 8;
    }
    param_3 = param_3 - 4;
    param_1 = puVar3;
    if (-1 < (int)param_3) {
      uVar8 = *param_2;
      param_1 = puVar3 + 1;
      *puVar3 = uVar8;
      param_2 = param_2 + 1;
    }
    param_4 = (byte)uVar8;
  }
  bVar13 = (bool)((byte)(param_3 >> 1) & 1);
  param_3 = param_3 << 0x1f;
  bVar12 = (int)param_3 < 0;
  if (bVar13) {
    pbVar4 = (byte *)((int)param_2 + 1);
    param_4 = (byte)*param_2;
    param_2 = (uint *)((int)param_2 + 2);
    in_r12 = *pbVar4;
  }
  puVar3 = param_2;
  if (bVar12) {
    puVar3 = (uint *)((int)param_2 + 1);
    param_3 = (uint)(byte)*param_2;
  }
  if (bVar13) {
    pbVar4 = (byte *)((int)param_1 + 1);
    *(byte *)param_1 = param_4;
    param_1 = (uint *)((int)param_1 + 2);
    *pbVar4 = in_r12;
  }
  puVar2 = param_1;
  if (bVar12) {
    puVar2 = (uint *)((int)param_1 + 1);
    *(byte *)param_1 = (byte)param_3;
  }
  return CONCAT44(puVar3,puVar2);
}


// ---- 0x1034A01A : creating function ----
// ---- requested 0x1034A01A ----

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_1034a01a(int param_1,int param_2,int param_3,undefined4 param_4)

{
  int iVar1;
  ushort *puVar2;
  ushort uVar3;
  undefined1 uVar4;
  int iVar5;
  undefined4 uVar6;
  int iVar7;
  undefined1 *puVar8;
  undefined4 uStack_18;
  
  if (param_2 == 0) {
    puVar8 = (undefined1 *)(param_1 + 0x1d);
  }
  else {
    puVar8 = (undefined1 *)(param_1 + 0x2b);
  }
  uStack_18 = param_4;
  FUN_1034ae8e(&uStack_18);
  if (*(int *)(param_1 + 0x18) != 0) {
    uVar4 = FUN_1034ae76(puVar8[7]);
    *(undefined1 *)(param_3 + 0x17) = uVar4;
    uVar4 = FUN_1034ae76(puVar8[8]);
    *(undefined1 *)(param_3 + 0x18) = uVar4;
    uVar4 = FUN_1034ae76(puVar8[9]);
    *(undefined1 *)(param_3 + 0x19) = uVar4;
    goto LAB_1034a08a;
  }
  if (param_2 == 0) {
    iVar5 = func_0x10349f6e((int)(short)uStack_18,param_1);
    if (iVar5 == 0) goto LAB_1034a06e;
LAB_1034a06a:
    uVar4 = 1;
  }
  else {
    if (*(char *)(param_1 + 0x2b) != -1) goto LAB_1034a06a;
LAB_1034a06e:
    uVar4 = 0;
  }
  *(undefined1 *)(param_3 + 0x17) = uVar4;
  uVar4 = FUN_1034ae76(*puVar8);
  *(undefined1 *)(param_3 + 0x18) = uVar4;
  uVar4 = FUN_1034ae76(puVar8[5]);
  *(undefined1 *)(param_3 + 0x19) = uVar4;
  uVar4 = FUN_1034ae76(puVar8[6]);
  *(undefined1 *)(param_3 + 0x1a) = uVar4;
LAB_1034a08a:
  uVar4 = FUN_1034ae76(puVar8[1]);
  *(undefined1 *)(param_3 + 0x1b) = uVar4;
  uVar4 = FUN_1034ae76(puVar8[3]);
  *(undefined1 *)(param_3 + 0x1c) = uVar4;
  uVar4 = FUN_1034ae76(puVar8[4]);
  *(undefined1 *)(param_3 + 0x1d) = uVar4;
  uVar4 = FUN_1034ae76(puVar8[2]);
  *(undefined1 *)(param_3 + 0x1e) = uVar4;
  if ((*(int *)(param_1 + 0x14) == 0) || (puVar8[3] != '\x01')) {
    *(undefined1 *)(param_3 + 0x1f) = 0;
    uVar6 = 0x20;
  }
  else {
    *(undefined1 *)(param_3 + 0x1f) = 1;
    iVar7 = FUN_102a1578((int)(short)uStack_18,_DAT_1034a2e0);
    iVar5 = _DAT_1034a2e0;
    uVar6 = 0;
    if (iVar7 != 0) {
      iVar7 = 0;
      do {
        iVar1 = iVar7 * 2;
        iVar7 = iVar7 + 1;
        puVar2 = (ushort *)(iVar5 + iVar1 + 0x40);
        uVar3 = *puVar2;
        *puVar2 = uVar3 << 8 | uVar3 >> 8;
      } while (iVar7 < 0x101);
      FUN_102368d4(param_3 + 0x20,_DAT_1034a2e0,0x242);
      return 0x262;
    }
  }
  return uVar6;
}


// ---- 0x1034AE9A : creating function ----
// ---- requested 0x1034AE9A ----

undefined4 FUN_1034ae9a(int param_1,int param_2,int param_3,undefined4 param_4)

{
  undefined1 uVar1;
  int iVar2;
  undefined1 *puVar3;
  undefined4 uStack_18;
  
  if (param_2 == 0) {
    puVar3 = (undefined1 *)(param_1 + 0x1d);
  }
  else {
    puVar3 = (undefined1 *)(param_1 + 0x2b);
  }
  uStack_18 = param_4;
  FUN_1034ae8e(&uStack_18);
  if (param_2 == 0) {
    iVar2 = func_0x10349f6e((int)(short)uStack_18,param_1);
    if (iVar2 != 0) goto LAB_1034aecc;
  }
  else if (*(char *)(param_1 + 0x2b) != -1) {
LAB_1034aecc:
    uVar1 = 1;
    goto LAB_1034aed2;
  }
  uVar1 = 0;
LAB_1034aed2:
  *(undefined1 *)(param_3 + 0x17) = uVar1;
  uVar1 = FUN_1034ae76(*puVar3);
  *(undefined1 *)(param_3 + 0x18) = uVar1;
  uVar1 = FUN_1034ae76(puVar3[0xd]);
  *(undefined1 *)(param_3 + 0x19) = uVar1;
  uVar1 = FUN_1034ae76(puVar3[10]);
  *(undefined1 *)(param_3 + 0x1b) = uVar1;
  uVar1 = FUN_1034ae76(puVar3[0xc]);
  *(undefined1 *)(param_3 + 0x1c) = uVar1;
  uVar1 = FUN_1034ae76(puVar3[0xb]);
  *(undefined1 *)(param_3 + 0x1e) = uVar1;
  return 0x20;
}


