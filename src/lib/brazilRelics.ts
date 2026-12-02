export interface ForestRelic {
  id: string;
  name: string;
  x: number;
  z: number;
  category: string;
  fact: string;
}

/**
 * Five collectible "Sementes de Luz" nestled safely near the Atlantic Forest trail edges.
 * Collecting them enriches the player's Diário da Floresta without altering core XP/coin rules (P11).
 */
export const BRAZIL_FOREST_RELICS: ForestRelic[] = [
  {
    id: 'relic-bromelia',
    name: 'Orvalho de Bromélia',
    x: -3.1,
    z: 2.2,
    category: 'Micro-ecossistema',
    fact: 'As folhas das bromélias da Mata Atlântica acumulam água da chuva, formando pequenos reservatórios que abrigam pererecas, libélulas e insetos polinizadores.',
  },
  {
    id: 'relic-ipe-rosa',
    name: 'Florada de Ipê-Rosa',
    x: 3.3,
    z: -3.6,
    category: 'Flora Nativa',
    fact: 'O ipê-rosa (Handroanthus impetiginosus) floresce na estação seca, oferecendo néctar essencial para beija-flores e abelhas sem ferrão nativas do Brasil.',
  },
  {
    id: 'relic-sapopema',
    name: 'Raiz de Sapopema',
    x: -3.2,
    z: -9.8,
    category: 'Estrutura da Mata',
    fact: 'Árvores gigantes da floresta tropical desenvolvem raízes tabulares (sapopemas) que ampliam a sustentação no solo raso e protegem as margens contra erosão.',
  },
  {
    id: 'relic-beija-flor',
    name: 'Pena do Beija-Luz',
    x: 3.0,
    z: -15.4,
    category: 'Polinização',
    fact: 'Beija-flores podem bater as asas mais de 50 vezes por segundo, pairando no ar para coletar néctar enquanto transportam pólen entre flores distantes.',
  },
  {
    id: 'relic-nascente',
    name: 'Cristal da Nascente',
    x: -2.9,
    z: -21.2,
    category: 'Ciclo da Água',
    fact: 'A mata ciliar funciona como uma esponja natural: suas raízes e serrapilheira filtram a chuva e recarregam os lençóis freáticos que alimentam os rios brasileiros.',
  },
];
