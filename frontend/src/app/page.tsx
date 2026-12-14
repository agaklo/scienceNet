import BackendStatus from "@/components/BackendStatus";

export default function Home() {
  return (
    <main className="container">
      <h1>ScienceNet</h1>
      <p>Wyszukiwarka zdjęć NASA – szkielet aplikacji.</p>
      <BackendStatus />
    </main>
  );
}
