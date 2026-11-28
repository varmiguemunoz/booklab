import { Link, useRouteError } from "react-router-dom";
import { paths } from "../lib/paths";

// Shown for a crash inside a page, and for any address that matches no route.
export function RouteError() {
  const error = useRouteError();
  const message = error instanceof Error ? error.message : "Esta página no existe.";

  return (
    <section className="route-error">
      <p className="error" role="alert">
        {message}
      </p>
      <Link className="link" to={paths.library}>
        Volver a la biblioteca
      </Link>
    </section>
  );
}
