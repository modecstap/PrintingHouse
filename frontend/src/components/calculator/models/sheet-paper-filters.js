export function sheetId(pressSheet, sheets) {
  const id = pressSheet?.id ?? "";
  if (id) {
    return id;
  }
  const paper = pressSheet?.paper;
  if (!paper?.name) {
    return "";
  }
  const match = sheets.find(
    (sheet) =>
      sheet.paper.name === paper.name &&
      String(sheet.paper.density) === String(paper.density) &&
      String(sheet.paper.thickness) === String(paper.thickness) &&
      sheet.paper.price_per_kilo === paper.price_per_kilo,
  );
  return match ? String(match.id) : "";
}

export function uniquePaperTypeOptionsFromSheets(sheets) {
  if (!sheets?.length) {
    return [];
  }
  return [...new Set(sheets.map((s) => s.paper.name))]
    .sort((a, b) => a.localeCompare(b))
    .map((name) => ({ value: name, label: name }));
}

export function uniquePaperDensityOptionsFromSheets(sheets) {
  if (!sheets?.length) {
    return [];
  }
  return [...new Set(sheets.map((s) => s.paper.density))]
    .sort((a, b) => a - b)
    .map((n) => ({ value: String(n), label: String(n) }));
}

export function uniquePaperDensityOptionsForType(sheets, paperType) {
  if (!paperType) {
    return [];
  }
  return uniquePaperDensityOptionsFromSheets(
    (sheets ?? []).filter((sheet) => sheet.paper.name === paperType),
  );
}

export function uniquePaperTypeOptionsForDensity(sheets, paperDensity) {
  if (!paperDensity) {
    return [];
  }
  return uniquePaperTypeOptionsFromSheets(
    (sheets ?? []).filter(
      (sheet) => String(sheet.paper.density) === String(paperDensity),
    ),
  );
}

export function pressSheetForTypeAndDensity(
  sheets,
  paperType,
  paperDensity,
  pressSheet,
) {
  if (!paperType || !paperDensity) {
    return null;
  }
  const filtered = filterSheetsByPaperFilters(sheets, paperType, paperDensity);
  const resolvedId = sheetId(pressSheet, sheets);
  if (resolvedId) {
    const current = filtered.find((sheet) => String(sheet.id) === resolvedId);
    if (current) {
      return current;
    }
  }
  return filtered[0] ?? null;
}

export function paperFiltersAfterTypeChange(sheets, currentDensity, nextType) {
  if (!nextType) {
    return { paperType: "", paperDensity: currentDensity };
  }
  const densityOptions = uniquePaperDensityOptionsForType(sheets, nextType);
  const densityStillValid = densityOptions.some(
    (opt) => opt.value === String(currentDensity),
  );
  const paperDensity = densityStillValid ? currentDensity : "";
  return {
    paperType: nextType,
    paperDensity,
  };
}

export function paperFiltersAfterDensityChange(sheets, currentType, nextDensity) {
  if (!nextDensity) {
    return { paperDensity: "", paperType: "" };
  }
  const typeOptions = uniquePaperTypeOptionsForDensity(sheets, nextDensity);
  const typeStillValid = typeOptions.some(
    (opt) => opt.value === String(currentType),
  );
  const paperType = typeStillValid ? currentType : "";
  return {
    paperDensity: nextDensity,
    paperType,
  };
}

export function filterSheetsByPaperFilters(
  sheets,
  paperTypeFilter,
  paperDensityFilter,
) {
  return sheets.filter((sheet) => {
    const typeOk =
      !paperTypeFilter || sheet.paper.name === paperTypeFilter;
    const densityOk =
      !paperDensityFilter ||
      String(sheet.paper.density) === String(paperDensityFilter);
    return typeOk && densityOk;
  });
}