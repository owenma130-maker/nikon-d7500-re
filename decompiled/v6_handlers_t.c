// ---- 0x1034A2BA : creating function ----
// ---- requested 0x1034A2BA ----

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int thunk_FUN_1034a0fc(undefined4 param_1,int param_2)

{
  char cVar1;
  undefined1 uVar2;
  uint uVar3;
  undefined1 *puVar4;
  int iVar5;
  int iVar6;
  undefined4 uVar7;
  short sVar8;
  uint uVar9;
  short sStack_84;
  char cStack_81;
  undefined1 auStack_80 [72];
  short sStack_38;
  
  uVar3 = (uint)(*(int *)(param_2 + 0x10) == 1);
  puVar4 = (undefined1 *)FUN_1021c7c0();
  FUN_1029f87c(puVar4,0x20);
  func_0x1034ae8e(&sStack_84);
  if (cStack_81 == '\0') {
    sVar8 = 0xc;
  }
  else {
    sVar8 = 0x3e;
  }
  iVar5 = FUN_102a0884((int)sStack_84,_DAT_1034a2e0 + -0x5c);
  iVar6 = _DAT_1034a2e0;
  if ((iVar5 == 0) && (sVar8 <= sStack_84)) {
    puVar4[2] = 2;
    iVar6 = FUN_1021c974(param_2,puVar4,0x20,0xffffffff);
    if (iVar6 == 0) {
      uVar7 = 0x2007;
    }
    else {
      uVar7 = 0x2001;
    }
    FUN_1021c8de(param_2,uVar7,0,0,iVar6 == 0);
    iVar6 = 1;
  }
  else {
    if (sStack_84 < sVar8) {
      uVar2 = *(undefined1 *)(param_2 + 0xc);
LAB_1034a1d8:
      *puVar4 = uVar2;
    }
    else {
      if (cStack_81 == '\0') {
        iVar5 = _DAT_1034a2dc + 0x16;
      }
      else {
        iVar5 = _DAT_1034a2dc + 0x56;
      }
      uVar9 = 0;
      do {
        cVar1 = *(char *)(_DAT_1034a2dc + 0x40 + uVar9);
        if (((cVar1 == '\0') || (cVar1 == '\x01')) &&
           (FUN_102a0884((int)*(short *)(iVar5 + uVar9 * 2),auStack_80),
           sStack_38 == *(short *)(iVar6 + -0x14))) {
          uVar2 = *(undefined1 *)(_DAT_1034a2dc + uVar9);
          goto LAB_1034a1d8;
        }
        uVar9 = uVar9 + 1;
      } while (uVar9 < 0x15);
    }
    puVar4[1] = *(int *)(iVar6 + -0x44) != 0;
    iVar5 = _DAT_1034a2e0;
    puVar4[2] = *(int *)(iVar6 + -0x48) != 0;
    FUN_10381f50(puVar4 + 3,iVar5 + -0x5c,0x14);
    if (*(short *)(iVar6 + -0x14) == 0x2cf) {
      iVar6 = func_0x1034ae9a(_DAT_1034a2e0 + -0x5c,uVar3,puVar4);
    }
    else {
      iVar6 = func_0x1034a01a();
    }
    if (iVar6 == 0) {
      FUN_1021c8de(param_2,0x2002,0,0,2);
      iVar6 = 0;
    }
    else {
      iVar6 = FUN_1021c974(param_2,puVar4,iVar6,0xffffffff);
      if (iVar6 == 0) {
        uVar7 = 0x2007;
      }
      else {
        uVar7 = 0x2001;
      }
      FUN_1021c8de(param_2,uVar7,0,0,iVar6 == 0);
    }
  }
  return iVar6;
}


// ---- 0x1034AE48 : creating function ----
// ---- requested 0x1034AE48 ----

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

undefined4 FUN_1034ae48(undefined4 param_1,int param_2)

{
  char cVar1;
  int iVar2;
  undefined4 uVar3;
  
  cVar1 = *(char *)(param_2 + 0x14);
  iVar2 = *(int *)(param_2 + 0x10);
  if (cVar1 == 1) {
    uVar3 = _DAT_1034af10;
  }
  else {
    uVar3 = _DAT_1034af0c;
  }
  *_DAT_1034af00 = uVar3;
  FUN_102ed1de();
  if (iVar2 == 1) {
    iVar2 = func_0x1034acbe();
  }
  else {
    iVar2 = func_0x1034abde((int)cVar1);
  }
  FUN_102ed254();
  if (iVar2 == 0) {
    uVar3 = 0x2007;
  }
  else {
    uVar3 = 0x2001;
  }
  FUN_1021c8de(param_2,uVar3,0,0,0);
  return 1;
}


// ---- 0x1034A430 : creating function ----
// ---- requested 0x1034A430 ----

undefined4 FUN_1034a430(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uStack_14;
  
  uStack_14 = param_4;
  func_0x1034ae8e(&uStack_14);
  FUN_102ed1de();
  iVar1 = func_0x102a3cb0((int)(short)uStack_14,0);
  FUN_102ed254();
  if (iVar1 == 0) {
    uVar2 = 0x2002;
  }
  else {
    uVar2 = 0x2001;
  }
  FUN_1021c8de(param_2,uVar2,0,0,0);
  return 1;
}


// ---- 0x1034A4E0 : creating function ----
// ---- requested 0x1034A4E0 ----

int FUN_1034a4e0(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  undefined1 uVar2;
  short *psVar3;
  int iVar4;
  undefined4 uVar5;
  undefined1 uStack_dc;
  undefined1 uStack_db;
  undefined1 uStack_da;
  undefined1 uStack_d9;
  undefined1 uStack_d8;
  undefined1 uStack_d7;
  undefined1 uStack_d6;
  undefined1 uStack_d5;
  undefined1 uStack_d4;
  undefined1 auStack_d3 [31];
  undefined1 auStack_b4 [8];
  undefined1 auStack_ac [8];
  undefined1 auStack_a4 [8];
  undefined1 auStack_9c [8];
  undefined1 auStack_94 [8];
  undefined1 auStack_8c [8];
  undefined1 auStack_84 [32];
  undefined1 auStack_64 [8];
  undefined1 auStack_5c [8];
  undefined1 auStack_54 [8];
  undefined1 auStack_4c [12];
  undefined4 uStack_40;
  short asStack_3c [8];
  undefined4 uStack_2c;
  undefined4 uStack_28;
  
  uStack_2c = param_1;
  uStack_28 = param_2;
  uStack_40 = FUN_1021c7c0();
  func_0x1034ae8e(asStack_3c);
  psVar3 = (short *)FUN_102a0592((int)asStack_3c[0]);
  if ((psVar3 == (short *)0x0) || (*(int *)(psVar3 + 2) != 0)) {
    FUN_1029f87c(uStack_40,0x27);
  }
  else {
    FUN_1023686c(auStack_b4,psVar3 + 0x16,0x70);
    uStack_dc = 1;
    uStack_db = func_0x1034af14(auStack_b4);
    if (*psVar3 == 0x2cf) {
      uStack_da = func_0x1034af14(auStack_64);
      uStack_d9 = func_0x1034af14(auStack_5c);
      uStack_d8 = func_0x1034af14(auStack_54);
      uStack_d7 = 0;
      uStack_d6 = func_0x1034af14(auStack_4c);
      uStack_d5 = 0;
      uStack_d4 = func_0x1034ae76((char)psVar3[0x4e]);
      iVar4 = 0;
      do {
        uVar2 = func_0x1034ae76(*(undefined1 *)((int)psVar3 + iVar4 * 0xe + 0xa7));
        iVar1 = iVar4 * 6;
        auStack_d3[iVar1] = uVar2;
        uVar2 = func_0x1034ae76((char)psVar3[iVar4 * 7 + 0x54]);
        auStack_d3[iVar1 + 1] = uVar2;
        uVar2 = func_0x1034ae76(*(undefined1 *)((int)psVar3 + iVar4 * 0xe + 0xa9));
        auStack_d3[iVar1 + 2] = uVar2;
        auStack_d3[iVar1 + 3] = 0;
        uVar2 = func_0x1034ae76((char)psVar3[iVar4 * 7 + 0x55]);
        iVar4 = iVar4 + 1;
        auStack_d3[iVar1 + 4] = uVar2;
        auStack_d3[iVar1 + 5] = 0;
      } while (iVar4 < 5);
    }
    else {
      uStack_db = func_0x1034af14(auStack_b4);
      uStack_da = func_0x1034af14(auStack_ac);
      uStack_d9 = func_0x1034af14(auStack_a4);
      uStack_d8 = func_0x1034af14(auStack_9c);
      uStack_d7 = func_0x1034af14(auStack_94);
      uStack_d6 = func_0x1034af14(auStack_8c);
      uStack_d5 = func_0x1034af14(auStack_84);
      uStack_d4 = func_0x1034ae76((char)psVar3[0x4e]);
      iVar4 = 0;
      do {
        uVar2 = func_0x1034ae76((char)psVar3[iVar4 * 7 + 0x4f]);
        iVar1 = iVar4 * 6;
        auStack_d3[iVar1] = uVar2;
        uVar2 = func_0x1034ae76(*(undefined1 *)((int)psVar3 + iVar4 * 0xe + 0x9f));
        auStack_d3[iVar1 + 1] = uVar2;
        uVar2 = func_0x1034ae76((char)psVar3[iVar4 * 7 + 0x50]);
        auStack_d3[iVar1 + 2] = uVar2;
        uVar2 = func_0x1034ae76(*(undefined1 *)((int)psVar3 + iVar4 * 0xe + 0xa1));
        auStack_d3[iVar1 + 3] = uVar2;
        uVar2 = func_0x1034ae76((char)psVar3[iVar4 * 7 + 0x51]);
        auStack_d3[iVar1 + 4] = uVar2;
        uVar2 = func_0x1034ae76(*(undefined1 *)((int)psVar3 + iVar4 * 0xe + 0xa3));
        iVar4 = iVar4 + 1;
        auStack_d3[iVar1 + 5] = uVar2;
      } while (iVar4 < 5);
    }
    FUN_102368d4(uStack_40,&uStack_dc,0x27);
  }
  iVar4 = FUN_1021c974(uStack_28,uStack_40,0x27,0xffffffff);
  if (iVar4 == 0) {
    uVar5 = 0x2007;
  }
  else {
    uVar5 = 0x2001;
  }
  FUN_1021c8de(uStack_28,uVar5,0,0,iVar4 == 0);
  return iVar4;
}


// ---- 0x1030E3B4 : creating function ----
// ---- requested 0x1030E3B4 ----

undefined4 FUN_1030e3b4(undefined4 param_1,int *param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined2 uVar2;
  uint uVar3;
  undefined4 uVar4;
  undefined2 *puVar5;
  undefined2 *puVar6;
  undefined1 uVar7;
  undefined4 uStack_1c;
  
  puVar5 = DAT_1030e70c;
  puVar6 = DAT_1030e70c + -0x14;
  *puVar6 = *(undefined2 *)((int)param_2 + 6);
  iVar1 = *param_2;
  *(undefined4 *)(puVar5 + -6) = 0;
  *(uint *)(puVar5 + -0x12) = iVar1 - 0xcU >> 2;
  uVar4 = DAT_1030e710;
  *(undefined4 *)(puVar5 + -4) = 0;
  *(undefined4 *)(puVar5 + -2) = uVar4;
  for (uVar3 = 0; uVar3 < *(uint *)(puVar5 + -0x12); uVar3 = uVar3 + 1) {
    *(int *)(puVar6 + uVar3 * 2 + 4) = param_2[uVar3 + 3];
  }
  uStack_1c = param_4;
  FUN_102fefce(0x10000000);
  iVar1 = FUN_102fee5a(DAT_1030e708,puVar6);
  if (iVar1 == 0) {
    iVar1 = FUN_102feffa(0x10000000,&uStack_1c,5000);
    if (iVar1 == 0) {
      uVar7 = *(undefined1 *)(DAT_1030e70c + 0x12);
      uVar4 = *(undefined4 *)(DAT_1030e70c + 2);
      puVar5 = DAT_1030e70c + 4;
      uVar2 = *DAT_1030e70c;
    }
    else {
      uVar2 = 0x2007;
      puVar5 = (undefined2 *)0x0;
      uVar7 = 1;
      uVar4 = 0;
    }
  }
  else {
    puVar5 = (undefined2 *)0x0;
    uVar2 = 0x2005;
    uVar4 = 0;
    uVar7 = 0;
  }
  FUN_1021c8de(param_2,uVar2,uVar4,puVar5,uVar7);
  return 1;
}


// ---- requested 0x1030E4DA ----

undefined4 FUN_1030e4da(undefined4 param_1,int *param_2,undefined4 param_3,undefined4 param_4)

{
  undefined2 *puVar1;
  undefined4 uVar2;
  int iVar3;
  undefined2 uVar4;
  uint uVar5;
  undefined2 *puVar6;
  undefined1 uVar7;
  undefined4 uStack_1c;
  
  puVar1 = DAT_1030e70c;
  puVar6 = DAT_1030e70c + -0x14;
  *puVar6 = *(undefined2 *)((int)param_2 + 6);
  *(uint *)(puVar1 + -0x12) = *param_2 - 0xcU >> 2;
  uStack_1c = param_4;
  uVar2 = FUN_1021c7d4();
  *(undefined4 *)(puVar1 + -6) = uVar2;
  uVar2 = FUN_1021c7c0();
  *(undefined4 *)(puVar1 + -4) = uVar2;
  *(undefined4 *)(puVar1 + -2) = DAT_1030e710;
  for (uVar5 = 0; uVar5 < *(uint *)(puVar1 + -0x12); uVar5 = uVar5 + 1) {
    *(int *)(puVar6 + uVar5 * 2 + 4) = param_2[uVar5 + 3];
  }
  FUN_102fefce(0x10000000);
  iVar3 = FUN_102fee5a(DAT_1030e708 + 2,puVar6);
  if (iVar3 == 0) {
    iVar3 = FUN_102feffa(0x10000000,&uStack_1c,5000);
    puVar1 = DAT_1030e70c;
    if (iVar3 == 0) {
      iVar3 = FUN_1021c852(param_2,*(undefined4 *)(DAT_1030e70c + 0x10),
                           *(undefined4 *)(DAT_1030e70c + 0xe),0xffffffff);
      if (iVar3 != 0) {
        uVar7 = *(undefined1 *)(puVar1 + 0x12);
        puVar6 = puVar1 + 4;
        uVar4 = *puVar1;
        uVar2 = *(undefined4 *)(puVar1 + 2);
        goto LAB_1030e42e;
      }
    }
    puVar6 = (undefined2 *)0x0;
    uVar4 = 0x2007;
    uVar2 = 0;
    uVar7 = 1;
  }
  else {
    puVar6 = (undefined2 *)0x0;
    uVar4 = 0x2005;
    uVar2 = 0;
    uVar7 = 1;
  }
LAB_1030e42e:
  FUN_1021c8de(param_2,uVar4,uVar2,puVar6,uVar7);
  return 1;
}


