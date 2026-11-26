export function resolvePaperSheetId(paperSheetId, paper, sheets) {
  if (paperSheetId) {
    return paperSheetId;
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
  paperSheetId,
  paper,
) {
  if (!paperType || !paperDensity) {
    return null;
  }
  const filtered = filterSheetsByPaperFilters(sheets, paperType, paperDensity);
  const resolvedId = resolvePaperSheetId(paperSheetId, paper, sheets);
  if (resolvedId) {
    const current = filtered.find((sheet) => String(sheet.id) === resolvedId);
    if (current) {
      return current;
    }
  }
  return filtered[0] ?? null;
}

export function paperFiltersAfterTypeChange(
  sheets,
  currentDensity,
  paperSheetId,
  paper,
  nextType,
) {
  if (!nextType) {
    return { paperType: "", paperDensity: currentDensity, keepSheet: false };
  }
  const densityOptions = uniquePaperDensityOptionsForType(sheets, nextType);
  const densityStillValid = densityOptions.some(
    (opt) => opt.value === String(currentDensity),
  );
  const paperDensity = densityStillValid ? currentDensity : "";
  const filtered = filterSheetsByPaperFilters(sheets, nextType, paperDensity);
  return {
    paperType: nextType,
    paperDensity,
    keepSheet: isSelectedPaperSheetInFilteredList(
      paperSheetId,
      paper,
      sheets,
      filtered,
    ),
  };
}

export function paperFiltersAfterDensityChange(
  sheets,
  currentType,
  paperSheetId,
  paper,
  nextDensity,
) {
  if (!nextDensity) {
    return { paperDensity: "", paperType: "", keepSheet: false };
  }
  const typeOptions = uniquePaperTypeOptionsForDensity(sheets, nextDensity);
  const typeStillValid = typeOptions.some(
    (opt) => opt.value === String(currentType),
  );
  const paperType = typeStillValid ? currentType : "";
  const filtered = filterSheetsByPaperFilters(sheets, paperType, nextDensity);
  return {
    paperDensity: nextDensity,
    paperType,
    keepSheet: isSelectedPaperSheetInFilteredList(
      paperSheetId,
      paper,
      sheets,
      filtered,
    ),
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

export function isSelectedPaperSheetInFilteredList(
  paperSheetId,
  paper,
  allSheets,
  filteredSheets,
) {
  const resolvedId = resolvePaperSheetId(paperSheetId, paper, allSheets);
  if (resolvedId === "") {
    return true;
  }
  return filteredSheets.some((s) => String(s.id) === resolvedId);
}
