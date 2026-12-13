// SPDX-License-Identifier: Apache-2.0
// Reference for the 44-byte arm64 processQmf argument block in extract-files.py.
// Input: x19 = Dap2Process, x21 = QMF buffer, w22 = metadata index,
// w8 = 68, flags from unsigned compare of w22 with 6.
// Both stack arguments are zero. Reuse those zeros for x3 and x7.
stp xzr, xzr, [sp]
umaddl x8, w22, w8, x19
ldr w2, [x19, #0x100]
ldr x4, [x19, #0x78]
add x8, x8, #0x148
csel x5, x8, xzr, lo
mov x1, x21
ldp x3, x7, [sp]
ldrb w6, [x19, #0xe8] // setHTParam(0x200), zero extends to a null pointer
cbz w6, 1f
add x6, x19, #0x2e0   // setHTParam(0x201), three signed integers
1: // original dap_cpdp_prepare_cqmf call
