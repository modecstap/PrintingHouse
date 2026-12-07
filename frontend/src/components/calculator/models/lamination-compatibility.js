/** Mirror of backend ``Format.accommodates`` for calculator filtering. */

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

function selectedLaminator(laminators, laminatorId) {
  if (!laminatorId || !laminators?.length) {
    return null;
  }
  return (
    laminators.find((row) => String(row.id) === String(laminatorId)) ?? null
  );
}

export function filmsForBlock(films, block, laminators) {
  const lamination = block.lamination;
  const target = blockTargetFormat(block);
  const laminator = selectedLaminator(laminators, block.laminate?.laminatorId);

  return (films ?? []).filter((film) => {
    if (!filmOkForLamination(film, lamination)) {
      return false;
    }
    if (laminator && !filmOkForLaminator(film, laminator)) {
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

/** Keep film, lamination mode, and laminator consistent with catalog filters. */
export function reconcileLaminationSelections(block, catalogs) {
  const films = catalogs?.films ?? [];
  const laminators = catalogs?.laminators ?? [];
  let lamination = block.lamination;
  let filmId = block.filmId;
  let laminate = { ...block.laminate };

  const blockForFilmFilter = {
    ...block,
    lamination,
    filmId,
    laminate: { ...laminate, laminatorId: "" },
  };
  const compatibleFilms = filmsForBlock(
    films,
    blockForFilmFilter,
    laminators,
  );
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
    filmId,
    laminate,
  };
}