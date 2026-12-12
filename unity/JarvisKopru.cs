// ═══════════════════════════════════════════════════════════════════════════
//  JarvisKopru.cs — J.A.R.V.I.S ↔ Unity Editör köprüsü  (yalnızca Editor, çalışma zamanına girmez)
//
//  KURULUM: bu dosyayı Unity projenizde  Assets/Editor/  klasörüne koyun (klasör yoksa oluşturun).
//           Jarvis'e şunu yazarsanız otomatik de kopyalar:   unity kur "C:\Projeler\BenimOyun"
//  NE YAPAR: 127.0.0.1:30020 üzerinde (yalnızca bu bilgisayardan erişilir) küçük bir dinleyici açar.
//            Jarvis'in Unity Odası'ndaki robotların hazırladığı JSON "sahne tarifini" alır ve sahneye kurar.
//            Rastgele C# kodu ÇALIŞTIRMAZ: yalnızca aşağıdaki sabit işlemleri yapar (sekil, bos, isik, kamera, ortam, parcacik, tekrar).
//  GÜVENLİK: isteği yalnızca  ~/.jarvis/toplanti/unity/token.txt  içindeki anahtarı bilen Jarvis gönderebilir;
//            tarayıcıdan gelen istekler (Origin başlığı olanlar) reddedilir; en çok 500 nesne; Play modunda çalışmaz.
//  GERİ ALMA: her tarif tek bir Undo adımıdır → Edit > Undo (Ctrl+Z). Hata olursa yarım kalanlar kendiliğinden geri alınır.
//  PENCERE : Menü  Jarvis > Köprü Penceresi  (durum, port, elle tarif yapıştırma)
//  Unity 2021 LTS ve üstü; Built-in, URP ve HDRP (HDRP'de ışık şiddetini elle ayarlayın) malzeme/şekil desteği vardır.
// ═══════════════════════════════════════════════════════════════════════════
#if UNITY_EDITOR
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Text;
using System.Threading;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;

namespace JarvisKopruSistemi
{
    // ---------- tarif şeması (JsonUtility ile okunur; Jarvis tarafında aynı alanlara göre denetlenip temizlenir) ----------
    [Serializable]
    public class JvOp
    {
        public string op, ad, tip, ebeveyn;
        public float[] konum, olcek, don, renk, hedef, alan, olcek_aralik, gokyuzu, ortam_renk, sis_renk;
        public float isik, siddet, menzil, fov, metal, puruz, aci, yogunluk, boyut, miktar, hiz, omur, yercekimi;
        public bool golge;
    }

    [Serializable]
    public class JvOpT : JvOp
    {
        public int say, tohum;
        public bool yaw;
        public JvOp[] ops;
    }

    [Serializable]
    public class JvTarif
    {
        public string ad, ekran;
        public bool yenile;           // true: aynı adlı önceki 'JV::<ad>' kökünü (yalnızca Jarvis'in kurduğunu) silip yerine kurar
        public JvOpT[] ops;
    }

    class Is
    {
        public string govde;
        public string sonuc;
        public ManualResetEvent bitti = new ManualResetEvent(false);
    }

    [InitializeOnLoad]
    public static class JarvisKopru
    {
        public const int MaxNesne = 500;
        const string AnaKlasor = "Assets/JarvisTasarim";
        const string MalzemeKlasor = "Assets/JarvisTasarim/Materyaller";
        const string MeshKlasor = "Assets/JarvisTasarim/Meshler";

        static HttpListener dinleyici;
        static Thread kanal;
        static volatile bool calisiyor;
        static readonly ConcurrentQueue<Is> kuyruk = new ConcurrentQueue<Is>();
        static string sUnity = "";
        static volatile string sSahne = "";
        public static string Durum = "başlamadı";
        public static string SonLog = "";
        public static int Port = 30020;

        // çalıştırma sırasında kullanılan geçici durum
        static List<GameObject> olusan;
        static Dictionary<string, GameObject> adlar;
        static StringBuilder gunluk;
        static bool kamVar;
        static GameObject kokGO;     // bu çalıştırmada kurulan her şey bu 'JV::<ad>' kökünün altına gider
        static Vector3 kamKonum, kamHedef;
        static float kamFov = 50f;
        static readonly Dictionary<string, Material> mcache = new Dictionary<string, Material>();

        // Unity Console'daki Error/Exception/Assert kayıtları (derleme hataları dahil). Yalnızca OKUNUR; Jarvis "Hata Odası" bunları inceler.
        class KonsolKayit { public int id; public string tur; public string mesaj; public string stack; public long z; }
        static readonly List<KonsolKayit> konsolKayitlari = new List<KonsolKayit>();
        static readonly object konsolKilit = new object();
        static int konsolId = 0;
        static volatile bool sDerleniyor = false;
        static volatile bool sOynuyor = false;

        static JarvisKopru()
        {
            sUnity = Application.unityVersion;
            Port = EditorPrefs.GetInt("JarvisKopru.Port", 30020);
            EditorApplication.update += Tick;
            Application.logMessageReceivedThreaded += KonsolAl;
            AssemblyReloadEvents.beforeAssemblyReload += KonsolBirak;
            AssemblyReloadEvents.beforeAssemblyReload += Durdur;
            EditorApplication.quitting += Durdur;
            Baslat();
        }

        static void KonsolBirak() { try { Application.logMessageReceivedThreaded -= KonsolAl; } catch (Exception) { } }

        static string Kirp(string s, int n) { if (s == null) return ""; return s.Length > n ? s.Substring(0, n) : s; }

        static void KonsolAl(string mesaj, string stack, LogType tur)
        {
            if (tur == LogType.Log || tur == LogType.Warning) return;
            try
            {
                lock (konsolKilit)
                {
                    long simdi = DateTimeOffset.UtcNow.ToUnixTimeSeconds();
                    // aynı saniyede art arda gelen aynı mesaj (her karede tekrarlanan hata) bir kez tutulur; yeniden derlemede aynı hata yine kaydedilir
                    if (konsolKayitlari.Count > 0 && konsolKayitlari[konsolKayitlari.Count - 1].mesaj == mesaj && konsolKayitlari[konsolKayitlari.Count - 1].z == simdi) return;
                    konsolKayitlari.Add(new KonsolKayit { id = ++konsolId, tur = tur.ToString(), mesaj = Kirp(mesaj, 600), stack = Kirp(stack, 900), z = simdi });
                    if (konsolKayitlari.Count > 60) konsolKayitlari.RemoveAt(0);
                }
            }
            catch (Exception) { }
        }

        static string KonsolJson(int sonra)
        {
            var sb = new StringBuilder();
            lock (konsolKilit)
            {
                sb.Append("{\"ok\":true,\"derleniyor\":").Append(sDerleniyor ? "true" : "false").Append(",\"oynuyor\":").Append(sOynuyor ? "true" : "false")
                  .Append(",\"son\":").Append(konsolId).Append(",\"hatalar\":[");
                bool ilk = true;
                foreach (var k in konsolKayitlari)
                {
                    if (k.id <= sonra) continue;
                    if (!ilk) sb.Append(',');
                    ilk = false;
                    sb.Append("{\"id\":").Append(k.id).Append(",\"t\":\"").Append(J(k.tur)).Append("\",\"m\":\"").Append(J(k.mesaj)).Append("\",\"s\":\"").Append(J(k.stack)).Append("\",\"z\":").Append(k.z).Append('}');
                }
                sb.Append("]}");
            }
            return sb.ToString();
        }

        // ---------------------------------------------------------------- HTTP
        public static void Baslat()
        {
            Durdur();
            try
            {
                dinleyici = new HttpListener();
                dinleyici.Prefixes.Add("http://127.0.0.1:" + Port + "/");
                try { dinleyici.Prefixes.Add("http://localhost:" + Port + "/"); } catch (Exception) { }
                dinleyici.Start();
            }
            catch (Exception e)
            {
                Durum = "Başlatılamadı (port " + Port + " dolu olabilir): " + e.Message;
                dinleyici = null;
                return;
            }
            calisiyor = true;
            kanal = new Thread(Dongu) { IsBackground = true, Name = "JarvisKopru" };
            kanal.Start();
            Durum = "Dinliyor: 127.0.0.1:" + Port;
        }

        public static void Durdur()
        {
            calisiyor = false;
            try { if (dinleyici != null) { dinleyici.Close(); } } catch (Exception) { }
            dinleyici = null;
            if (Durum.StartsWith("Dinliyor")) Durum = "durdu";
        }

        static void Dongu()
        {
            var d = dinleyici;
            while (calisiyor && d != null)
            {
                HttpListenerContext c;
                try { c = d.GetContext(); }
                catch (Exception) { break; }
                var cc = c;
                ThreadPool.QueueUserWorkItem(_ => Isle(cc));
            }
        }

        static string TokenYolu()
        {
            string home = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
            return Path.Combine(Path.Combine(Path.Combine(Path.Combine(home, ".jarvis"), "toplanti"), "unity"), "token.txt");
        }

        static string TokenOku()
        {
            try { return File.ReadAllText(TokenYolu()).Trim(); } catch (Exception) { return ""; }
        }

        static void Yanit(HttpListenerContext c, int kod, string govde)
        {
            try
            {
                byte[] b = Encoding.UTF8.GetBytes(govde);
                c.Response.StatusCode = kod;
                c.Response.ContentType = "application/json; charset=utf-8";
                c.Response.ContentLength64 = b.Length;
                c.Response.OutputStream.Write(b, 0, b.Length);
                c.Response.OutputStream.Close();
            }
            catch (Exception) { }
        }

        static void Isle(HttpListenerContext c)
        {
            try
            {
                var rq = c.Request;
                string host = (rq.Headers["Host"] ?? "").Split(':')[0];
                if (host != "127.0.0.1" && host != "localhost") { Yanit(c, 403, "{\"ok\":false,\"err\":\"host\"}"); return; }
                string yol = rq.Url.AbsolutePath;
                if (rq.HttpMethod == "GET" && yol == "/jarvis/info")
                {
                    Yanit(c, 200, "{\"ok\":true,\"unity\":\"" + J(sUnity) + "\",\"sahne\":\"" + J(sSahne) + "\",\"surum\":3}");
                    return;
                }
                if (rq.HttpMethod == "GET" && yol == "/jarvis/sahne")
                {
                    if (rq.Headers["X-Jarvis"] != "1" || rq.Headers["Origin"] != null) { Yanit(c, 403, "{\"ok\":false,\"err\":\"yasak\"}"); return; }
                    string tk = TokenOku();
                    if (string.IsNullOrEmpty(tk) || rq.Headers["X-Key"] != tk) { Yanit(c, 401, "{\"ok\":false,\"err\":\"anahtar uyusmuyor\"}"); return; }
                    var js = new Is { govde = "__SAHNE__" };
                    kuyruk.Enqueue(js);
                    if (!js.bitti.WaitOne(20000)) { Yanit(c, 504, "{\"ok\":false,\"err\":\"Unity zamaninda yanit vermedi\"}"); return; }
                    Yanit(c, 200, js.sonuc ?? "{\"ok\":false}");
                    return;
                }
                if (rq.HttpMethod == "GET" && yol == "/jarvis/konsol")
                {
                    if (rq.Headers["X-Jarvis"] != "1" || rq.Headers["Origin"] != null) { Yanit(c, 403, "{\"ok\":false,\"err\":\"yasak\"}"); return; }
                    string tk2 = TokenOku();
                    if (string.IsNullOrEmpty(tk2) || rq.Headers["X-Key"] != tk2) { Yanit(c, 401, "{\"ok\":false,\"err\":\"anahtar uyusmuyor\"}"); return; }
                    int sonra = 0;
                    int.TryParse(rq.QueryString["sonra"] ?? "0", out sonra);
                    Yanit(c, 200, KonsolJson(sonra));
                    return;
                }
                if (rq.HttpMethod == "POST" && yol == "/jarvis/yenile")
                {
                    // Script değişikliğinden sonra Unity'nin derlemesini tetikler (AssetDatabase.Refresh); başka hiçbir şey yapmaz.
                    if (rq.Headers["X-Jarvis"] != "1" || rq.Headers["Origin"] != null) { Yanit(c, 403, "{\"ok\":false,\"err\":\"yasak\"}"); return; }
                    string tk3 = TokenOku();
                    if (string.IsNullOrEmpty(tk3) || rq.Headers["X-Key"] != tk3) { Yanit(c, 401, "{\"ok\":false,\"err\":\"anahtar uyusmuyor\"}"); return; }
                    var jy = new Is { govde = "__YENILE__" };
                    kuyruk.Enqueue(jy);
                    if (!jy.bitti.WaitOne(15000)) { Yanit(c, 504, "{\"ok\":false,\"err\":\"Unity zamaninda yanit vermedi\"}"); return; }
                    Yanit(c, 200, jy.sonuc ?? "{\"ok\":true}");
                    return;
                }
                if (rq.HttpMethod == "POST" && yol == "/jarvis/calistir")
                {
                    if (rq.Headers["X-Jarvis"] != "1" || rq.Headers["Origin"] != null) { Yanit(c, 403, "{\"ok\":false,\"err\":\"yasak\"}"); return; }
                    string tok = TokenOku();
                    if (string.IsNullOrEmpty(tok) || rq.Headers["X-Key"] != tok) { Yanit(c, 401, "{\"ok\":false,\"err\":\"anahtar uyusmuyor (Jarvis token.txt)\"}"); return; }
                    if (rq.ContentLength64 > 400000) { Yanit(c, 413, "{\"ok\":false,\"err\":\"tarif cok buyuk\"}"); return; }
                    string govde;
                    using (var sr = new StreamReader(rq.InputStream, Encoding.UTF8)) govde = sr.ReadToEnd();
                    var is_ = new Is { govde = govde };
                    kuyruk.Enqueue(is_);
                    if (!is_.bitti.WaitOne(90000)) { Yanit(c, 504, "{\"ok\":false,\"err\":\"Unity zamanında yanıt vermedi (editör meşgul olabilir)\"}"); return; }
                    Yanit(c, 200, is_.sonuc ?? "{\"ok\":false,\"err\":\"sonuc yok\"}");
                    return;
                }
                Yanit(c, 404, "{\"ok\":false,\"err\":\"yok\"}");
            }
            catch (Exception) { try { c.Response.Abort(); } catch (Exception) { } }
        }

        // ---------------------------------------------------------------- ana iş parçacığı
        static void Tick()
        {
            try { sSahne = SceneManager.GetActiveScene().name; } catch (Exception) { }
            try { sDerleniyor = EditorApplication.isCompiling || EditorApplication.isUpdating; sOynuyor = EditorApplication.isPlaying; } catch (Exception) { }
            Is j;
            while (kuyruk.TryDequeue(out j))
            {
                bool yenile = false;
                try
                {
                    if (j.govde == "__YENILE__") { j.sonuc = "{\"ok\":true}"; yenile = true; }
                    else j.sonuc = j.govde == "__SAHNE__" ? SahneOzet() : Calistir(j.govde);
                }
                catch (Exception e) { j.sonuc = Sonuc(false, 0, 0, "Köprü hatası: " + e.Message, false); }
                j.bitti.Set();
                if (yenile) { try { AssetDatabase.Refresh(); } catch (Exception) { } }
            }
        }

        static string J(string s)
        {
            if (s == null) return "";
            var sb = new StringBuilder();
            foreach (char ch in s)
            {
                if (ch == '\\') sb.Append("\\\\");
                else if (ch == '"') sb.Append("\\\"");
                else if (ch == '\n') sb.Append("\\n");
                else if (ch == '\r') { }
                else if (ch == '\t') sb.Append(' ');
                else if (ch < 32) { }
                else sb.Append(ch);
            }
            return sb.ToString();
        }

        static string Sonuc(bool ok, int adet, int geri, string err, bool ekran)
        {
            string log = gunluk != null ? gunluk.ToString() : "";
            if (log.Length > 1200) log = log.Substring(log.Length - 1200);
            SonLog = (ok ? "✔ " : "✖ ") + (ok ? adet + " nesne kuruldu. " : err + " ") + log;
            return "{\"ok\":" + (ok ? "true" : "false") + ",\"olusan\":" + adet + ",\"geri\":" + geri + ",\"ekran\":" + (ekran ? "true" : "false") +
                   ",\"err\":\"" + J(err) + "\",\"log\":\"" + J(log) + "\",\"unity\":\"" + J(sUnity) + "\"}";
        }

        static void Not(string s)
        {
            if (gunluk != null && gunluk.Length < 3000) gunluk.Append(s).Append('\n');
        }

        // ---------------------------------------------------------------- sahneyi oku (yalnızca OKUR, hiçbir şeyi değiştirmez)
        static string SahneOzet()
        {
            var sb = new StringBuilder();
            try
            {
                var sc = SceneManager.GetActiveScene();
                var kokler = sc.GetRootGameObjects();
                int renderer = 0, isik = 0, kamera = 0, toplam = 0;
                var jv = new StringBuilder();
                var diger = new StringBuilder();
                int jvN = 0, dgN = 0;
                foreach (var k in kokler)
                {
                    if (k == null) continue;
                    foreach (var tr in k.GetComponentsInChildren<Transform>(true)) toplam++;
                    renderer += k.GetComponentsInChildren<Renderer>(true).Length;
                    isik += k.GetComponentsInChildren<Light>(true).Length;
                    kamera += k.GetComponentsInChildren<Camera>(true).Length;
                    var p = k.transform.position;
                    string satir = "{\"ad\":\"" + J(k.name) + "\",\"cocuk\":" + k.transform.childCount + ",\"konum\":[" + p.x.ToString("0.##", System.Globalization.CultureInfo.InvariantCulture) + "," + p.y.ToString("0.##", System.Globalization.CultureInfo.InvariantCulture) + "," + p.z.ToString("0.##", System.Globalization.CultureInfo.InvariantCulture) + "]}";
                    if (k.name.StartsWith("JV::")) { if (jvN++ < 40) { if (jv.Length > 0) jv.Append(','); jv.Append(satir); } }
                    else { if (dgN++ < 40) { if (diger.Length > 0) diger.Append(','); diger.Append(satir); } }
                }
                sb.Append("{\"ok\":true,\"sahne\":\"").Append(J(sc.name)).Append("\",\"unity\":\"").Append(J(sUnity)).Append("\",\"toplam\":").Append(toplam)
                  .Append(",\"renderer\":").Append(renderer).Append(",\"isik\":").Append(isik).Append(",\"kamera\":").Append(kamera)
                  .Append(",\"boru\":\"").Append(J(BoruHatti())).Append("\",\"jarvis\":[").Append(jv).Append("],\"diger\":[").Append(diger).Append("]}");
            }
            catch (Exception e) { return "{\"ok\":false,\"err\":\"" + J(e.Message) + "\"}"; }
            return sb.ToString();
        }

        // ---------------------------------------------------------------- tarifi çalıştır
        public static string Calistir(string json)
        {
            gunluk = new StringBuilder();
            olusan = new List<GameObject>();
            adlar = new Dictionary<string, GameObject>();
            kamVar = false;
            kokGO = null;
            if (EditorApplication.isPlaying) return Sonuc(false, 0, 0, "Unity Play modunda; önce Play'i durdurun.", false);
            if (EditorApplication.isCompiling || EditorApplication.isUpdating) return Sonuc(false, 0, 0, "Unity derleme/yükleme yapıyor; birkaç saniye sonra tekrar deneyin.", false);
            JvTarif t;
            try { t = JsonUtility.FromJson<JvTarif>(json); }
            catch (Exception e) { return Sonuc(false, 0, 0, "Tarif JSON okunamadı: " + e.Message, false); }
            if (t == null || t.ops == null || t.ops.Length == 0) return Sonuc(false, 0, 0, "Tarifte işlem yok.", false);

            Undo.IncrementCurrentGroup();
            int grup = Undo.GetCurrentGroup();
            Undo.SetCurrentGroupName("Jarvis: " + (string.IsNullOrEmpty(t.ad) ? "tarif" : t.ad));
            try
            {
                string kokAd = "JV::" + (string.IsNullOrEmpty(t.ad) ? "tarif" : t.ad);
                if (t.yenile)
                {
                    // Yalnızca adı 'JV::' ile başlayan ve tam bu adı taşıyan kök silinir; kullanıcının kendi nesnelerine dokunulmaz.
                    foreach (var kok in SceneManager.GetActiveScene().GetRootGameObjects())
                        if (kok != null && kok.name == kokAd && kokAd.StartsWith("JV::")) { Undo.DestroyObjectImmediate(kok); Not("Önceki '" + kokAd + "' yenilendi."); }
                }
                kokGO = new GameObject(kokAd);
                Kaydet(kokGO, null, kokAd);
                foreach (var op in t.ops)
                {
                    if (olusan.Count > MaxNesne) throw new Exception("Nesne sınırı (" + MaxNesne + ") aşıldı.");
                    Uygula(op, null);
                }
            }
            catch (Exception e)
            {
                int n = olusan.Count;
                Undo.RevertAllDownToGroup(grup);
                return Sonuc(false, 0, n, e.Message, false);
            }
            Undo.CollapseUndoOperations(grup);
            AssetDatabase.SaveAssets();
            try { EditorSceneManager.MarkSceneDirty(SceneManager.GetActiveScene()); } catch (Exception) { }

            Bounds b = new Bounds(Vector3.zero, Vector3.one);
            bool bv = false;
            foreach (var go in olusan)
            {
                if (go == null) continue;
                foreach (var r in go.GetComponentsInChildren<Renderer>())
                {
                    if (!bv) { b = r.bounds; bv = true; } else b.Encapsulate(r.bounds);
                }
            }
            if (olusan.Count > 0)
            {
                var kokler = new List<UnityEngine.Object>();
                foreach (var go in olusan) if (go != null && go.transform.parent == null) kokler.Add(go);
                Selection.objects = kokler.ToArray();
            }
            Vector3 kp = kamKonum, kh = kamHedef;
            if (!kamVar && bv)
            {
                float fov = 50f;
                float dist = Mathf.Max(3f, b.extents.magnitude / Mathf.Sin(fov * 0.5f * Mathf.Deg2Rad) * 0.9f);
                kh = b.center;
                kp = b.center + new Vector3(-0.8f, 0.5f, -1f).normalized * dist;
                kamFov = fov;
            }
            try
            {
                var sv = SceneView.lastActiveSceneView;
                if (sv != null && (kamVar || bv))
                {
                    sv.LookAt(kh, Quaternion.LookRotation((kh - kp).normalized), (kp - kh).magnitude * 0.5f, false, false);
                }
            }
            catch (Exception) { }
            bool ekranOk = false;
            if (!string.IsNullOrEmpty(t.ekran) && (kamVar || bv))
            {
                try { ekranOk = Ekran(t.ekran, kp, kh, kamFov); }
                catch (Exception e) { Not("Ekran görüntüsü alınamadı: " + e.Message); }
            }
            return Sonuc(true, olusan.Count, 0, "", ekranOk);
        }

        // ---------------------------------------------------------------- yardımcılar
        static Vector3 V(float[] a, Vector3 def)
        {
            if (a == null || a.Length < 3) return def;
            return new Vector3(a[0], a[1], a[2]);
        }

        static Color Renk(float[] a, Color def)
        {
            if (a == null || a.Length < 3) return def;
            return new Color(Mathf.Clamp01(a[0]), Mathf.Clamp01(a[1]), Mathf.Clamp01(a[2]), 1f);
        }

        static void KlasorHazirla(string yol)
        {
            string[] p = yol.Split('/');
            string cur = p[0];
            for (int i = 1; i < p.Length; i++)
            {
                string next = cur + "/" + p[i];
                if (!AssetDatabase.IsValidFolder(next)) AssetDatabase.CreateFolder(cur, p[i]);
                cur = next;
            }
        }

        static Shader Bul(params string[] adlar_)
        {
            foreach (var a in adlar_) { var s = Shader.Find(a); if (s != null) return s; }
            return null;
        }

        static string BoruHatti()
        {
            var rp = GraphicsSettings.currentRenderPipeline;
            return rp != null ? rp.GetType().Name : "";
        }

        static Shader LitShader()
        {
            string n = BoruHatti();
            Shader s = null;
            if (n.Contains("Universal")) s = Bul("Universal Render Pipeline/Lit");
            else if (n.Contains("HD")) s = Bul("HDRP/Lit");
            if (s == null) s = Bul("Standard", "Universal Render Pipeline/Lit", "Sprites/Default");
            return s;
        }

        static Shader ParcacikShader()
        {
            string n = BoruHatti();
            if (n.Contains("Universal")) return Bul("Universal Render Pipeline/Particles/Unlit", "Sprites/Default");
            return Bul("Particles/Standard Unlit", "Legacy Shaders/Particles/Additive", "Sprites/Default");
        }

        static string Anahtar(Color c, float isik, float metal, float puruz, string on)
        {
            return on + ((int)(c.r * 255)).ToString("x2") + ((int)(c.g * 255)).ToString("x2") + ((int)(c.b * 255)).ToString("x2") +
                   "_e" + Mathf.RoundToInt(isik * 10) + "_m" + Mathf.RoundToInt(metal * 100) + "_p" + Mathf.RoundToInt(puruz * 100);
        }

        static Material Malzeme(float[] renk, float isik, float metal, float puruz, bool parcacik)
        {
            Color c = Renk(renk, Color.white);
            string key = Anahtar(c, isik, metal, puruz, parcacik ? "P_" : "M_");
            Material m;
            if (mcache.TryGetValue(key, out m) && m != null) return m;
            string yol = MalzemeKlasor + "/" + key + ".mat";
            KlasorHazirla(MalzemeKlasor);
            m = AssetDatabase.LoadAssetAtPath<Material>(yol);
            if (m == null)
            {
                Shader sh = parcacik ? ParcacikShader() : LitShader();
                if (sh == null) throw new Exception("Uygun shader bulunamadı (render pipeline?).");
                m = new Material(sh);
                if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
                if (m.HasProperty("_Color")) m.SetColor("_Color", c);
                if (!parcacik)
                {
                    if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", Mathf.Clamp01(metal));
                    if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 1f - Mathf.Clamp01(puruz));
                    if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", 1f - Mathf.Clamp01(puruz));
                    if (isik > 0f)
                    {
                        Color e = new Color(c.r * isik, c.g * isik, c.b * isik, 1f);
                        if (m.HasProperty("_EmissionColor"))
                        {
                            m.EnableKeyword("_EMISSION");
                            m.SetColor("_EmissionColor", e);
                            m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.BakedEmissive;
                        }
                        if (m.HasProperty("_EmissiveColor")) m.SetColor("_EmissiveColor", e);
                    }
                }
                AssetDatabase.CreateAsset(m, yol);
            }
            mcache[key] = m;
            return m;
        }

        // ---- üretilen şekiller: koni, piramit, halka (Unity'de hazır karşılığı yok) ----
        static Mesh KoniMesh(int seg, string ad)
        {
            string yol = MeshKlasor + "/" + ad + ".asset";
            KlasorHazirla(MeshKlasor);
            var m = AssetDatabase.LoadAssetAtPath<Mesh>(yol);
            if (m != null) return m;
            m = new Mesh { name = ad };
            var v = new List<Vector3>(); var n = new List<Vector3>(); var uv = new List<Vector2>(); var t = new List<int>();
            float r = 0.5f, h = 1f;
            bool duz = seg <= 8;
            for (int i = 0; i < seg; i++)
            {
                float a0 = (float)i / seg * Mathf.PI * 2f, a1 = (float)(i + 1) / seg * Mathf.PI * 2f, am = (a0 + a1) * 0.5f;
                Vector3 p0 = new Vector3(Mathf.Cos(a0) * r, -0.5f, Mathf.Sin(a0) * r);
                Vector3 p1 = new Vector3(Mathf.Cos(a1) * r, -0.5f, Mathf.Sin(a1) * r);
                Vector3 ap = new Vector3(0f, 0.5f, 0f);
                Vector3 nm = new Vector3(Mathf.Cos(am) * h, r, Mathf.Sin(am) * h).normalized;
                Vector3 n0 = duz ? nm : new Vector3(Mathf.Cos(a0) * h, r, Mathf.Sin(a0) * h).normalized;
                Vector3 n1 = duz ? nm : new Vector3(Mathf.Cos(a1) * h, r, Mathf.Sin(a1) * h).normalized;
                int k = v.Count;
                v.Add(ap); n.Add(nm); uv.Add(new Vector2(0.5f, 1f));
                v.Add(p1); n.Add(n1); uv.Add(new Vector2((i + 1f) / seg, 0f));
                v.Add(p0); n.Add(n0); uv.Add(new Vector2((float)i / seg, 0f));
                t.Add(k); t.Add(k + 1); t.Add(k + 2);
            }
            int c0 = v.Count;
            v.Add(new Vector3(0f, -0.5f, 0f)); n.Add(Vector3.down); uv.Add(new Vector2(0.5f, 0.5f));
            for (int i = 0; i <= seg; i++)
            {
                float a = (float)i / seg * Mathf.PI * 2f;
                v.Add(new Vector3(Mathf.Cos(a) * r, -0.5f, Mathf.Sin(a) * r)); n.Add(Vector3.down);
                uv.Add(new Vector2(0.5f + Mathf.Cos(a) * 0.5f, 0.5f + Mathf.Sin(a) * 0.5f));
            }
            for (int i = 0; i < seg; i++) { t.Add(c0); t.Add(c0 + 1 + i); t.Add(c0 + 2 + i); }
            m.SetVertices(v); m.SetNormals(n); m.SetUVs(0, uv); m.SetTriangles(t, 0);
            m.RecalculateBounds();
            AssetDatabase.CreateAsset(m, yol);
            return m;
        }

        static Mesh HalkaMesh()
        {
            string yol = MeshKlasor + "/JV_Halka.asset";
            KlasorHazirla(MeshKlasor);
            var m = AssetDatabase.LoadAssetAtPath<Mesh>(yol);
            if (m != null) return m;
            m = new Mesh { name = "JV_Halka" };
            const int U = 32, W = 12;
            float R = 0.46f, r = 0.04f;
            var v = new List<Vector3>(); var n = new List<Vector3>(); var uv = new List<Vector2>(); var t = new List<int>();
            for (int i = 0; i <= U; i++)
            {
                float u = (float)i / U * Mathf.PI * 2f;
                for (int j = 0; j <= W; j++)
                {
                    float w = (float)j / W * Mathf.PI * 2f;
                    v.Add(new Vector3((R + r * Mathf.Cos(w)) * Mathf.Cos(u), r * Mathf.Sin(w), (R + r * Mathf.Cos(w)) * Mathf.Sin(u)));
                    n.Add(new Vector3(Mathf.Cos(w) * Mathf.Cos(u), Mathf.Sin(w), Mathf.Cos(w) * Mathf.Sin(u)));
                    uv.Add(new Vector2((float)i / U, (float)j / W));
                }
            }
            for (int i = 0; i < U; i++)
                for (int j = 0; j < W; j++)
                {
                    int a = i * (W + 1) + j, b = (i + 1) * (W + 1) + j, c = i * (W + 1) + j + 1, d = (i + 1) * (W + 1) + j + 1;
                    t.Add(a); t.Add(c); t.Add(b);
                    t.Add(b); t.Add(c); t.Add(d);
                }
            m.SetVertices(v); m.SetNormals(n); m.SetUVs(0, uv); m.SetTriangles(t, 0);
            m.RecalculateBounds();
            AssetDatabase.CreateAsset(m, yol);
            return m;
        }

        static GameObject Kaydet(GameObject go, GameObject ebeveyn, string ad)
        {
            Undo.RegisterCreatedObjectUndo(go, "Jarvis: " + ad);
            olusan.Add(go);
            if (ebeveyn != null) go.transform.SetParent(ebeveyn.transform, false);
            return go;
        }

        static GameObject EbeveynBul(JvOp op, GameObject varsayilan)
        {
            if (varsayilan != null) return varsayilan;
            if (!string.IsNullOrEmpty(op.ebeveyn))
            {
                GameObject p;
                if (adlar.TryGetValue(op.ebeveyn, out p) && p != null) return p;
                Not("Uyarı: ebeveyn '" + op.ebeveyn + "' bulunamadı, kök olarak eklendi.");
            }
            return kokGO;
        }

        static void Isimle(string ad, GameObject go)
        {
            if (!string.IsNullOrEmpty(ad) && !adlar.ContainsKey(ad)) adlar[ad] = go;
        }

        // ---------------------------------------------------------------- işlemler
        static void Uygula(JvOp op, GameObject varsayilanEbeveyn)
        {
            if (op == null || string.IsNullOrEmpty(op.op)) return;
            string ad = string.IsNullOrEmpty(op.ad) ? op.op : op.ad;
            switch (op.op)
            {
                case "sekil": Sekil(op, ad, varsayilanEbeveyn); break;
                case "bos":
                    {
                        var go = Kaydet(new GameObject(ad), EbeveynBul(op, varsayilanEbeveyn), ad);
                        Yerlestir(go, op);
                        Isimle(ad, go);
                        break;
                    }
                case "isik": Isik(op, ad, varsayilanEbeveyn); break;
                case "parcacik": Parcacik(op, ad, varsayilanEbeveyn); break;
                case "kamera":
                    kamVar = true;
                    kamKonum = V(op.konum, new Vector3(-8, 5, -10));
                    kamHedef = V(op.hedef, Vector3.zero);
                    kamFov = op.fov > 1f ? op.fov : 50f;
                    break;
                case "ortam": Ortam(op); break;
                case "tekrar": Tekrar((JvOpT)op, ad); break;
                default: Not("Uyarı: bilinmeyen işlem '" + op.op + "' atlandı."); break;
            }
        }

        static void Yerlestir(GameObject go, JvOp op)
        {
            bool yerel = go.transform.parent != null;
            Vector3 k = V(op.konum, Vector3.zero);
            Quaternion r = Quaternion.Euler(V(op.don, Vector3.zero));
            if (yerel) { go.transform.localPosition = k; go.transform.localRotation = r; }
            else { go.transform.position = k; go.transform.rotation = r; }
        }

        static void Sekil(JvOp op, string ad, GameObject varsayilan)
        {
            Vector3 o = V(op.olcek, Vector3.one);
            GameObject go;
            string tip = op.tip ?? "kup";
            switch (tip)
            {
                case "kup": go = GameObject.CreatePrimitive(PrimitiveType.Cube); break;
                case "kure": go = GameObject.CreatePrimitive(PrimitiveType.Sphere); break;
                case "silindir": go = GameObject.CreatePrimitive(PrimitiveType.Cylinder); o = new Vector3(o.x, o.y * 0.5f, o.z); break;
                case "kapsul": go = GameObject.CreatePrimitive(PrimitiveType.Capsule); o = new Vector3(o.x, o.y * 0.5f, o.z); break;
                case "duzlem": go = GameObject.CreatePrimitive(PrimitiveType.Plane); o = new Vector3(o.x / 10f, 1f, o.z / 10f); break;
                case "koni":
                case "piramit":
                    go = new GameObject(ad);
                    go.AddComponent<MeshFilter>().sharedMesh = tip == "koni" ? KoniMesh(28, "JV_Koni") : KoniMesh(4, "JV_Piramit");
                    go.AddComponent<MeshRenderer>();
                    break;
                case "halka":
                    go = new GameObject(ad);
                    go.AddComponent<MeshFilter>().sharedMesh = HalkaMesh();
                    go.AddComponent<MeshRenderer>();
                    break;
                default: throw new Exception("Bilinmeyen şekil tipi: " + tip);
            }
            go.name = ad;
            Kaydet(go, EbeveynBul(op, varsayilan), ad);
            Yerlestir(go, op);
            go.transform.localScale = o;
            var rend = go.GetComponent<Renderer>();
            if (rend != null)
            {
                rend.sharedMaterial = Malzeme(op.renk, op.isik, op.metal, op.puruz, false);
                rend.shadowCastingMode = tip == "duzlem" ? ShadowCastingMode.Off : ShadowCastingMode.On;
            }
            Isimle(ad, go);
        }

        static void Isik(JvOp op, string ad, GameObject varsayilan)
        {
            var go = new GameObject(ad);
            Kaydet(go, EbeveynBul(op, varsayilan), ad);
            Yerlestir(go, op);
            var l = go.AddComponent<Light>();
            string tip = op.tip ?? "nokta";
            l.type = tip == "yon" ? LightType.Directional : (tip == "spot" ? LightType.Spot : LightType.Point);
            l.color = Renk(op.renk, Color.white);
            l.intensity = op.siddet > 0f ? op.siddet : 1f;
            l.range = op.menzil > 0f ? op.menzil : 15f;
            if (tip == "spot") l.spotAngle = op.aci > 1f ? op.aci : 40f;
            l.shadows = op.golge ? LightShadows.Soft : LightShadows.None;
            Isimle(ad, go);
        }

        static void Parcacik(JvOp op, string ad, GameObject varsayilan)
        {
            var go = new GameObject(ad);
            Kaydet(go, EbeveynBul(op, varsayilan), ad);
            Yerlestir(go, op);
            var ps = go.AddComponent<ParticleSystem>();
            var main = ps.main;
            Color c = Renk(op.renk, Color.white);
            main.startColor = c;
            main.startSize = op.boyut > 0f ? op.boyut : 0.15f;
            main.startSpeed = op.hiz > 0f ? op.hiz : 1f;
            main.startLifetime = op.omur > 0f ? op.omur : 3f;
            main.gravityModifier = op.yercekimi;
            main.maxParticles = 600;
            var em = ps.emission;
            em.rateOverTime = op.miktar > 0f ? op.miktar : 20f;
            var sh = ps.shape;
            sh.shapeType = ParticleSystemShapeType.Cone;
            sh.angle = op.aci > 0f ? op.aci : 20f;
            sh.radius = 0.3f;
            var pr = go.GetComponent<ParticleSystemRenderer>();
            pr.sharedMaterial = Malzeme(op.renk, 0f, 0f, 0f, true);
            Isimle(ad, go);
        }

        static void Ortam(JvOp op)
        {
            if (op.ortam_renk != null && op.ortam_renk.Length >= 3)
            {
                RenderSettings.ambientMode = AmbientMode.Flat;
                RenderSettings.ambientLight = Renk(op.ortam_renk, Color.gray);
            }
            if (op.yogunluk > 0f)
            {
                RenderSettings.fog = true;
                RenderSettings.fogMode = FogMode.ExponentialSquared;
                RenderSettings.fogDensity = Mathf.Clamp(op.yogunluk, 0.0005f, 0.2f);
                RenderSettings.fogColor = Renk(op.sis_renk, new Color(0.5f, 0.55f, 0.65f));
            }
            if (op.gokyuzu != null && op.gokyuzu.Length >= 3)
            {
                Shader sh = Bul("Skybox/Procedural");
                if (sh == null) { Not("Uyarı: gökyüzü shader'ı bulunamadı (HDRP?); gökyüzü elle ayarlanmalı."); }
                else
                {
                    Color g = Renk(op.gokyuzu, new Color(0.4f, 0.6f, 0.9f));
                    string yol = MalzemeKlasor + "/Gok_" + ((int)(g.r * 255)).ToString("x2") + ((int)(g.g * 255)).ToString("x2") + ((int)(g.b * 255)).ToString("x2") + ".mat";
                    KlasorHazirla(MalzemeKlasor);
                    var sky = AssetDatabase.LoadAssetAtPath<Material>(yol);
                    if (sky == null)
                    {
                        sky = new Material(sh);
                        if (sky.HasProperty("_SkyTint")) sky.SetColor("_SkyTint", g);
                        if (sky.HasProperty("_GroundColor")) sky.SetColor("_GroundColor", g * 0.4f);
                        if (sky.HasProperty("_Exposure")) sky.SetFloat("_Exposure", 1.1f);
                        AssetDatabase.CreateAsset(sky, yol);
                    }
                    RenderSettings.skybox = sky;
                }
            }
            DynamicGI.UpdateEnvironment();
            Not("Ortam ayarlandı (not: ortam/sis/gökyüzü Ctrl+Z ile geri alınmaz; Window > Rendering > Lighting).");
        }

        static void Tekrar(JvOpT op, string ad)
        {
            int say = Mathf.Clamp(op.say, 1, 300);
            float[] al = (op.alan != null && op.alan.Length >= 4) ? op.alan : new float[] { -10, 10, -10, 10 };
            float[] oa = (op.olcek_aralik != null && op.olcek_aralik.Length >= 2) ? op.olcek_aralik : new float[] { 1, 1 };
            Vector3 taban = V(op.konum, Vector3.zero);
            var rnd = new System.Random(op.tohum);
            GameObject ust = new GameObject(ad + "_grup");
            Kaydet(ust, EbeveynBul(op, null), ad + "_grup");
            Isimle(ad + "_grup", ust);
            for (int i = 0; i < say; i++)
            {
                if (olusan.Count > MaxNesne) throw new Exception("Nesne sınırı (" + MaxNesne + ") aşıldı (tekrar).");
                float x = al[0] + (float)rnd.NextDouble() * (al[1] - al[0]);
                float z = al[2] + (float)rnd.NextDouble() * (al[3] - al[2]);
                float s = oa[0] + (float)rnd.NextDouble() * (oa[1] - oa[0]);
                float yaw = op.yaw ? (float)rnd.NextDouble() * 360f : 0f;
                var g = new GameObject(ad + "_" + (i + 1));
                Kaydet(g, ust, g.name);
                g.transform.localPosition = new Vector3(x, taban.y, z);
                g.transform.localRotation = Quaternion.Euler(0f, yaw, 0f);
                g.transform.localScale = new Vector3(s, s, s);
                if (op.ops != null)
                    foreach (var c in op.ops)
                    {
                        if (c == null || c.op == "tekrar" || c.op == "kamera" || c.op == "ortam") continue;
                        Uygula(c, g);
                    }
            }
        }

        // ---------------------------------------------------------------- ekran görüntüsü
        static bool Ekran(string yol, Vector3 kp, Vector3 kh, float fov)
        {
            string home = Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
            string izinli = Path.GetFullPath(Path.Combine(Path.Combine(Path.Combine(home, ".jarvis"), "toplanti"), "unity"));
            string tam = Path.GetFullPath(yol);
            if (!tam.StartsWith(izinli, StringComparison.OrdinalIgnoreCase) || !tam.EndsWith(".jpg", StringComparison.OrdinalIgnoreCase))
            {
                Not("Ekran yolu izinli klasör dışında; atlandı.");
                return false;
            }
            var go = new GameObject("JV_EkranKamera");
            go.hideFlags = HideFlags.HideAndDontSave;
            RenderTexture rt = null;
            Texture2D tex = null;
            try
            {
                var cam = go.AddComponent<Camera>();
                cam.fieldOfView = fov > 1f ? fov : 50f;
                cam.nearClipPlane = 0.1f;
                cam.farClipPlane = 2000f;
                cam.transform.position = kp;
                cam.transform.rotation = Quaternion.LookRotation((kh - kp).normalized, Vector3.up);
                if (RenderSettings.skybox != null) cam.clearFlags = CameraClearFlags.Skybox;
                else { cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0.08f, 0.1f, 0.14f); }
                rt = RenderTexture.GetTemporary(1280, 720, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
                cam.targetTexture = rt;
                cam.Render();
                var prev = RenderTexture.active;
                RenderTexture.active = rt;
                tex = new Texture2D(1280, 720, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0);
                tex.Apply();
                RenderTexture.active = prev;
                cam.targetTexture = null;
                Directory.CreateDirectory(Path.GetDirectoryName(tam));
                File.WriteAllBytes(tam, tex.EncodeToJPG(85));
                return true;
            }
            finally
            {
                if (rt != null) RenderTexture.ReleaseTemporary(rt);
                if (tex != null) UnityEngine.Object.DestroyImmediate(tex);
                UnityEngine.Object.DestroyImmediate(go);
            }
        }
    }

    // ---------------------------------------------------------------- küçük pencere
    public class JarvisKopruPencere : EditorWindow
    {
        string tarif = "";
        string port = "";
        Vector2 kayd, kayd2;

        [MenuItem("Jarvis/Köprü Penceresi")]
        static void Ac() { GetWindow<JarvisKopruPencere>("Jarvis Köprüsü"); }

        void OnEnable() { port = JarvisKopru.Port.ToString(); }

        void OnGUI()
        {
            GUILayout.Label("J.A.R.V.I.S ↔ Unity köprüsü", EditorStyles.boldLabel);
            EditorGUILayout.HelpBox("Durum: " + JarvisKopru.Durum + "\nJarvis'te 'unity' yazarak Unity Odası'nı açın. Tarifler tek Undo adımıdır (Ctrl+Z).", MessageType.Info);
            GUILayout.BeginHorizontal();
            GUILayout.Label("Port", GUILayout.Width(40));
            port = GUILayout.TextField(port, GUILayout.Width(70));
            if (GUILayout.Button("Uygula / yeniden başlat", GUILayout.Width(170)))
            {
                int p;
                if (int.TryParse(port, out p) && p >= 1024 && p <= 65535) { JarvisKopru.Port = p; EditorPrefs.SetInt("JarvisKopru.Port", p); }
                JarvisKopru.Baslat();
            }
            GUILayout.EndHorizontal();
            GUILayout.Space(8);
            GUILayout.Label("Elle tarif (Jarvis'in 'Kod' sekmesindeki JSON'u yapıştırın):");
            kayd = EditorGUILayout.BeginScrollView(kayd, GUILayout.Height(150));
            tarif = EditorGUILayout.TextArea(tarif, GUILayout.ExpandHeight(true));
            EditorGUILayout.EndScrollView();
            if (GUILayout.Button("Sahneye kur"))
            {
                string r = JarvisKopru.Calistir(tarif);
                Repaint();
                Debug.Log("[Jarvis] " + JarvisKopru.SonLog);
                if (r.Contains("\"ok\":false")) EditorUtility.DisplayDialog("Jarvis", JarvisKopru.SonLog, "Tamam");
            }
            GUILayout.Space(6);
            GUILayout.Label("Son sonuç:");
            kayd2 = EditorGUILayout.BeginScrollView(kayd2, GUILayout.Height(80));
            EditorGUILayout.LabelField(JarvisKopru.SonLog, EditorStyles.wordWrappedLabel);
            EditorGUILayout.EndScrollView();
        }
    }
}
#endif
