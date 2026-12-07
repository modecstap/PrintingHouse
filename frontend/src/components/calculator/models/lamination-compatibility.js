/** Mirror of backend ``Format.accommodates`` for calculator filtering. */

import { filmKindLabel } from "../../../lib/catalog-parsers";
import { catalogFirstId } from "./binding-kinds";

export function formatAccommodates(outer, inner) {
  const innerW = Number(inner.width);
  const innerH = Number(inner.height);
  const outerW = Number(outer.width);
  const outerH = Number(outer.height);
  for (const [w, h] of [
    [outerW, outerH],
    [outerH, outerW],
  ]) {
    if (w >= innerW && h >= innerH) {
      return true;
    }
  }
  return false;
}

export function filmOkForLamination(film, lamination) {
  if (film.kind === "PACKET") {
    return lamination === "ONE_ONE";
  }
  return lamination === "ONE_ZERO" || lamination === "ONE_ONE";
}

export function filmOkForLaminator(film, laminator) {
  return film.kind === laminator.kind;
}

function blockTargetFormat(block) {
  return {
    width: Number(block.target?.width),
    height: Number(block.target?.height),
  };
}

function targetSizeIsSet(target) {
  return target.width > 0 && target.height > 0;
}

export function filmsForBlock(films, block) {
  const lamination = block.lamination;
  const target = blockTargetFormat(block);
  const filmKind = block.filmKind;
  const filmCoating = block.filmCoating;
  const filmDensity = block.filmDensity;

  return (films ?? []).filter((film) => {
    if (filmKind && film.kind !== filmKind) {
      return false;
    }
    if (filmCoating && film.coating?.name !== filmCoating) {
      return false;
    }
    if (filmDensity && String(film.density) !== String(filmDensity)) {
      return false;
    }
    if (!filmOkForLamination(film, lamination)) {
      return false;
    }
    if (
      film.kind === "PACKET" &&
      film.format &&
      targetSizeIsSet(target) &&
      !formatAccommodates(film.format, target)
    ) {
      return false;
    }
    return true;
  });
}

export function laminatorsForFilm(laminators, film, lamination) {
  const list = laminators ?? [];
  if (film) {
    return list.filter((row) => row.kind === film.kind);
  }
  if (lamination === "ONE_ZERO") {
    return list.filter((row) => row.kind === "ROLL");
  }
  return list;
}

function filmById(films, filmId) {
  if (!filmId) {
    return null;
  }
  return (
    (films ?? []).find((row) => String(row.id) === String(filmId)) ?? null
  );
}

export function filmKindOptionsForBlock(films, block) {
  const kinds = [
    ...new Set(
      filmsForBlock(films, {
        ...block,
        filmKind: "",
        filmCoating: "",
        filmDensity: "",
        filmId: "",
      }).map((film) => film.kind),
    ),
  ];
  return kinds.map((kind) => ({
    value: kind,
    label: filmKindLabel(kind),
  }));
}

export function filmCoatingOptionsForBlock(films, block) {
  const names = [
    ...new Set(
      filmsForBlock(films, {
        ...block,
        filmCoating: "",
        filmDensity: "",
        filmId: "",
      })
        .map((film) => film.coating?.name)
        .filter(Boolean),
    ),
  ];
  return names
    .sort((a, b) => a.localeCompare(b))
    .map((name) => ({ value: name, label: name }));
}

export function filmDensityOptionsForBlock(films, block) {
  const densities = [
    ...new Set(
      filmsForBlock(films, {
        ...block,
        filmDensity: "",
        filmId: "",
      }).map((film) => film.density),
    ),
  ];
  return densities
    .sort((a, b) => a - b)
    .map((density) => ({
      value: String(density),
      label: String(density),
    }));
}

/** Keep film, lamination mode, and laminator consistent with catalog filters. */
export function reconcileLaminationSelections(block, catalogs) {
  const films = catalogs?.films ?? [];
  const laminators = catalogs?.laminators ?? [];
  let lamination = block.lamination;
  let filmKind = block.filmKind;
  let filmCoating = block.filmCoating;
  let filmDensity = block.filmDensity;
  let filmId = block.filmId;
  let laminate = { ...block.laminate };

  const filmsForLamination = filmsForBlock(films, {
    ...block,
    lamination,
    filmKind: "",
    filmCoating: "",
    filmDensity: "",
    filmId: "",
  });

  const filmFromId = filmId ? filmById(films, filmId) : null;
  if (filmFromId && !filmKind) {
    filmKind = filmFromId.kind ?? "";
  }
  if (filmFromId && !filmCoating) {
    filmCoating = filmFromId.coating?.name ?? "";
  }
  if (filmFromId && !filmDensity) {
    filmDensity =
      filmFromId.density != null ? String(filmFromId.density) : "";
  }

  const kindCompatible =
    filmKind && filmsForLamination.some((row) => row.kind === filmKind);
  if (!kindCompatible) {
    filmKind = filmsForLamination[0]?.kind ?? "";
  }

  const filmsForKind = filmsForBlock(films, {
    ...block,
    lamination,
    filmKind,
    filmCoating: "",
    filmDensity: "",
    filmId: "",
  });

  const coatingCompatible =
    filmCoating &&
    filmsForKind.some((row) => row.coating?.name === filmCoating);
  if (!coatingCompatible) {
    filmCoating = filmsForKind[0]?.coating?.name ?? "";
  }

  const filmsForCoating = filmsForBlock(films, {
    ...block,
    lamination,
    filmKind,
    filmCoating,
    filmDensity: "",
    filmId: "",
  });

  const densityCompatible =
    filmDensity &&
    filmsForCoating.some(
      (row) => String(row.density) === String(filmDensity),
    );
  if (!densityCompatible) {
    const firstDensity = filmsForCoating[0]?.density;
    filmDensity = firstDensity != null ? String(firstDensity) : "";
  }

  const compatibleFilms = filmsForBlock(films, {
    ...block,
    lamination,
    filmKind,
    filmCoating,
    filmDensity,
    filmId: "",
  });
  const filmCompatible =
    filmId &&
    compatibleFilms.some((row) => String(row.id) === String(filmId));
  if (!filmCompatible) {
    filmId = catalogFirstId(compatibleFilms);
  }

  const film = filmById(films, filmId);
  if (film?.kind === "PACKET") {
    lamination = "ONE_ONE";
  }
  if (film?.kind) {
    filmKind = film.kind;
  }
  if (film?.coating?.name) {
    filmCoating = film.coating.name;
  }
  if (film?.density != null) {
    filmDensity = String(film.density);
  }

  const compatibleLaminators = laminatorsForFilm(
    laminators,
    film,
    lamination,
  );
  const laminatorOk =
    laminate.laminatorId &&
    compatibleLaminators.some(
      (row) => String(row.id) === String(laminate.laminatorId),
    );
  laminate = {
    ...laminate,
    laminatorId: laminatorOk
      ? laminate.laminatorId
      : catalogFirstId(compatibleLaminators),
  };

  return {
    ...block,
    lamination,
    filmKind,
    filmCoating,
    filmDensity,
    filmId,
    laminate,
  };
}