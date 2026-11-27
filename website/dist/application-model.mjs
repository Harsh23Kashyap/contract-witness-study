export function inventoryPolicy(stock, request, remaining, mode) {
  const domain =
    Number.isInteger(stock) &&
    Number.isInteger(request) &&
    Number.isInteger(remaining) &&
    stock >= 0 &&
    request >= 0 &&
    request <= stock;
  const reference = domain && remaining === stock - request && remaining >= 0;
  const candidate =
    mode === "missing-update"
      ? domain && remaining >= 0
      : mode === "restricted-input"
        ? domain &&
          stock === 0 &&
          remaining === stock - request &&
          remaining >= 0
        : reference;
  return { reference, candidate, expected: stock - request };
}
