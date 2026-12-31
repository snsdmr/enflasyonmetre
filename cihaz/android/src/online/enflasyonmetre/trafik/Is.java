package online.enflasyonmetre.trafik;
import android.app.job.*; import android.content.*;
import java.io.*; import java.net.*; import java.text.SimpleDateFormat; import java.util.*;
/** 15 dakikada bir, Wi-Fi ya da mobil internetle uyanir; gonderdigini sikistirir. Once arsive sorar; kayit varsa hicbir sey indirmez. */
public class Is extends JobService {
  static final String ARSIV = "https://script.google.com/macros/s/AKfycbyiiJOo6ZJDfAXb45pddrzmYA3g0PpN3FSL-J15sDXfd9A_yV-6NuEMuSIiYq-I3RUtGQ/exec", IBB = "https://tkmservices.ibb.gov.tr/web/api/TrafficData/v4/SegmentData";
  static void kur(Context c) {
    JobScheduler s = (JobScheduler) c.getSystemService(Context.JOB_SCHEDULER_SERVICE);
    for (JobInfo j : s.getAllPendingJobs()) if (j.getId() == 1) return;
    JobInfo.Builder b = new JobInfo.Builder(1, new ComponentName(c, Is.class)).setPeriodic(15 * 60 * 1000L).setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY).setPersisted(true);
    if (android.os.Build.VERSION.SDK_INT >= 26) b.setRequiresBatteryNotLow(true);
    s.schedule(b.build());
  }
  static boolean tv(Context c) { return c.getPackageManager().hasSystemFeature("android.software.leanback"); }
  static String ad(Context c) { return c.getSharedPreferences("d", 0).getString("ad", (tv(c) ? "Televizyon " : "Telefon ") + android.os.Build.MODEL); }
  static void durdur(Context c) { ((JobScheduler) c.getSystemService(Context.JOB_SCHEDULER_SERVICE)).cancel(1); }
  static byte[] al(String u, byte[] veri) throws IOException {
    HttpURLConnection b = (HttpURLConnection) new URL(u).openConnection(); b.setConnectTimeout(20000); b.setReadTimeout(60000); b.setRequestProperty("User-Agent", "enflasyonmetre-bot/1.0 (+https://enflasyonmetre.online)");
    try {
      if (veri != null) { b.setDoOutput(true); b.setRequestProperty("Content-Type", "text/plain;charset=utf-8"); b.setFixedLengthStreamingMode(veri.length); b.setInstanceFollowRedirects(false); try (OutputStream o = b.getOutputStream()) { o.write(veri); } }
      int k = b.getResponseCode();
      if (veri != null && k >= 300 && k < 400) return al(b.getHeaderField("Location"), null);
      if (k != 200) throw new IOException("kod " + k);
      ByteArrayOutputStream d = new ByteArrayOutputStream(); byte[] t = new byte[16384]; int n; try (InputStream i = b.getInputStream()) { while ((n = i.read(t)) > 0) d.write(t, 0, n); } return d.toByteArray();
    } finally { b.disconnect(); }
  }
  static byte[] sik(byte[] b) throws IOException { ByteArrayOutputStream d = new ByteArrayOutputStream(); java.util.zip.GZIPOutputStream z = new java.util.zip.GZIPOutputStream(d); z.write(b); z.close(); return android.util.Base64.encode(d.toByteArray(), android.util.Base64.NO_WRAP); }
  static synchronized String kaydet(Context c, boolean elle) {
    String s;
    try {
      String k = "&ad=" + URLEncoder.encode(ad(c), "UTF-8") + "&t=" + (tv(c) ? "televizyon" : "telefon");
      if (!new String(al(ARSIV + "?f=trafiksor" + (elle ? "" : "&y=1") + k, null), "UTF-8").contains("BOS")) s = "Kayıt zaten vardı, bir şey indirilmedi";
      else s = new String(al(ARSIV + "?" + k.substring(1), sik(al(IBB, null))), "UTF-8").contains("tamam") ? "Trafik kaydedildi" : "Arşiv kaydı kabul etmedi";
    } catch (Exception e) { s = "Bağlanamadı (" + e.getClass().getSimpleName() + ")"; }
    s = new SimpleDateFormat("d MMMM HH.mm", new Locale("tr")).format(new Date()) + ": " + s;
    c.getSharedPreferences("d", 0).edit().putString("son", s).apply(); android.util.Log.i("TRAFIK", s); return s;
  }
  @Override public boolean onStartJob(final JobParameters p) { new Thread(new Runnable() { public void run() { android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_LOWEST); kaydet(Is.this, false); jobFinished(p, false); } }).start(); return true; }
  @Override public boolean onStopJob(JobParameters p) { return false; }
}
