// A fixed list keeps the town counts clean and keeps free text (addresses, phone numbers) out of the database.
export type Town = { id: string; label: string; from: string | null };

export const TOWNS: Town[] = [
  { id: "hyderabad", label: "హైదరాబాద్", from: "హైదరాబాద్ నుండి" },
  { id: "warangal", label: "వరంగల్", from: "వరంగల్ నుండి" },
  { id: "vijayawada", label: "విజయవాడ", from: "విజయవాడ నుండి" },
  { id: "visakhapatnam", label: "విశాఖపట్నం", from: "విశాఖపట్నం నుండి" },
  { id: "guntur", label: "గుంటూరు", from: "గుంటూరు నుండి" },
  { id: "tirupati", label: "తిరుపతి", from: "తిరుపతి నుండి" },
  { id: "karimnagar", label: "కరీంనగర్", from: "కరీంనగర్ నుండి" },
  { id: "khammam", label: "ఖమ్మం", from: "ఖమ్మం నుండి" },
  { id: "nizamabad", label: "నిజామాబాద్", from: "నిజామాబాద్ నుండి" },
  { id: "nalgonda", label: "నల్గొండ", from: "నల్గొండ నుండి" },
  { id: "mahbubnagar", label: "మహబూబ్‌నగర్", from: "మహబూబ్‌నగర్ నుండి" },
  { id: "adilabad", label: "ఆదిలాబాద్", from: "ఆదిలాబాద్ నుండి" },
  { id: "siddipet", label: "సిద్దిపేట", from: "సిద్దిపేట నుండి" },
  { id: "medak", label: "మెదక్", from: "మెదక్ నుండి" },
  { id: "nellore", label: "నెల్లూరు", from: "నెల్లూరు నుండి" },
  { id: "rajahmundry", label: "రాజమండ్రి", from: "రాజమండ్రి నుండి" },
  { id: "kakinada", label: "కాకినాడ", from: "కాకినాడ నుండి" },
  { id: "eluru", label: "ఏలూరు", from: "ఏలూరు నుండి" },
  { id: "ongole", label: "ఒంగోలు", from: "ఒంగోలు నుండి" },
  { id: "kurnool", label: "కర్నూలు", from: "కర్నూలు నుండి" },
  { id: "anantapur", label: "అనంతపురం", from: "అనంతపురం నుండి" },
  { id: "kadapa", label: "కడప", from: "కడప నుండి" },
  { id: "srikakulam", label: "శ్రీకాకుళం", from: "శ్రీకాకుళం నుండి" },
  { id: "vizianagaram", label: "విజయనగరం", from: "విజయనగరం నుండి" },
  { id: "bengaluru", label: "బెంగళూరు", from: "బెంగళూరు నుండి" },
  { id: "chennai", label: "చెన్నై", from: "చెన్నై నుండి" },
  { id: "abroad", label: "విదేశాల్లో", from: "విదేశాల నుండి" },
  { id: "other", label: "ఇతర ప్రాంతం", from: null },
];

export const townById = (id?: string | null) => TOWNS.find((t) => t.id === id) || null;
