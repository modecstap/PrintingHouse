import { useEffect, useState } from "react";
import { errorText } from "../../../lib/error-text";
import { fetchReferences } from "../../references/api/references";

export function usePresets() {
  const [state, setState] = useState({
    status: "loading",
    references: [],
    message: null,
  });

  useEffect(() => {
    const controller = new AbortController();
    fetchReferences(controller.signal)
      .then((references) => {
        if (controller.signal.aborted) {
          return;
        }
        setState({ status: "success", references, message: null });
      })
      .catch((error) => {
        if (error?.name === "AbortError" || controller.signal.aborted) {
          return;
        }
        setState({
          status: "error",
          references: [],
          message: errorText(error, "Не удалось загрузить пресеты"),
        });
      });
    return () => controller.abort();
  }, []);

  return state;
}
