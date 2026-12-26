import { useEffect, useState } from "react";

export default function Escudo({ src, nombre, className = "" }) {
  const [fallo, setFallo] = useState(false);

  useEffect(() => setFallo(false), [src]);

  return src && !fallo ? (
    <img
      className={`ft-crest ${className}`}
      src={src}
      alt=""
      loading="lazy"
      onError={() => setFallo(true)}
    />
  ) : (
    <span
      className={`ft-crest-placeholder ${className}`}
      aria-hidden="true"
    >
      {String(nombre ?? "FC")
        .trim()
        .split(/\s+/)
        .slice(0, 2)
        .map((s) => s[0])
        .join("")
        .toUpperCase() || "FC"}
    </span>
  );
}
