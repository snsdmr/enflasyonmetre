package online.enflasyonmetre.trafik;
import android.app.Activity; import android.content.*; import android.graphics.Color; import android.os.*; import android.provider.Settings; import android.view.*; import android.widget.*;
public class Ana extends Activity {
  TextView durum; boolean acik;
  Button dugme(LinearLayout k, String y, View.OnClickListener t) { Button b = new Button(this); b.setText(y); b.setAllCaps(false); b.setTextSize(17); b.setOnClickListener(t); LinearLayout.LayoutParams l = new LinearLayout.LayoutParams(-1, -2); l.topMargin = 24; k.addView(b, l); return b; }
  TextView yazi(LinearLayout k, String y, int p, int r) { TextView t = new TextView(this); t.setText(y); t.setTextSize(p); t.setTextColor(r); t.setPadding(0, 0, 0, 28); t.setLineSpacing(0, 1.2f); k.addView(t); return t; }
  @Override protected void onCreate(Bundle b) {
    super.onCreate(b); final SharedPreferences s = getSharedPreferences("d", 0); acik = s.getBoolean("acik", true); if (acik) Is.kur(this);
    ScrollView e = new ScrollView(this); e.setBackgroundColor(Color.WHITE); e.setFitsSystemWindows(true); LinearLayout k = new LinearLayout(this); k.setFocusableInTouchMode(true); k.setOrientation(LinearLayout.VERTICAL); k.setPadding(56, 72, 56, 56); e.addView(k);
    yazi(k, "Trafik Kaydı", 28, 0xFFDC0005);
    yazi(k, "Bu cihaz 15 dakikada bir İstanbul'un yol yoğunluğunu Enflasyonmetre arşivine yollar. Başka bir cihaz kaydettiyse bir şey indirmez. Bildirim göstermez. Kişisel bilgi okumaz ve göndermez. Bu ekranı kapatabilirsin.", 17, 0xFF1D1D1F);
    yazi(k, "Bu cihazın adı", 15, 0xFF5F6066).setPadding(0, 0, 0, 0);
    final EditText ad = new EditText(this); ad.setText(Is.ad(this)); ad.setTextSize(19); ad.setSingleLine(true); ad.setFilters(new android.text.InputFilter[]{new android.text.InputFilter.LengthFilter(28)}); k.addView(ad, new LinearLayout.LayoutParams(-1, -2));
    ad.addTextChangedListener(new android.text.TextWatcher() { public void beforeTextChanged(CharSequence x, int a, int c, int d) {} public void onTextChanged(CharSequence x, int a, int c, int d) {} public void afterTextChanged(android.text.Editable x) { String y = x.toString().trim(); if (y.length() > 0) s.edit().putString("ad", y).apply(); } });
    durum = yazi(k, s.getString("son", "Henüz kayıt yok"), 17, 0xFF5F6066);
    dugme(k, "Şimdi dene", new View.OnClickListener() { public void onClick(View v) { durum.setText("Deneniyor"); new Thread(new Runnable() { public void run() { final String r = Is.kaydet(getApplicationContext(), true); runOnUiThread(new Runnable() { public void run() { durum.setText(r); } }); } }).start(); } }).requestFocus();
    dugme(k, "Arka planda çalışmasına izin ver", new View.OnClickListener() { public void onClick(View v) { try { startActivity(new Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS)); } catch (Exception x) { durum.setText("Bu cihazda böyle bir ayar yok, gerek de yok"); } } });
    final Button[] d = new Button[1];
    d[0] = dugme(k, acik ? "Kaydı durdur" : "Kaydı başlat", new View.OnClickListener() { public void onClick(View v) { acik = !acik; s.edit().putBoolean("acik", acik).apply(); if (acik) Is.kur(Ana.this); else Is.durdur(Ana.this); d[0].setText(acik ? "Kaydı durdur" : "Kaydı başlat"); durum.setText(acik ? "Kayıt açık" : "Kayıt durduruldu"); } });
    setContentView(e);
  }
}
