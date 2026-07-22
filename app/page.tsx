import type { Metadata } from "next";
import GrinderLab from "./GrinderLab";

export const metadata: Metadata = {
  title: "Lithic — Gemstone Grinder Lab",
  description: "Explore three sculptural grinder shells and the V5 intermeshing gemstone mechanism in real time.",
};

export default function Home() {
  return <GrinderLab />;
}
