package ru.eaglesteam.app;

import android.app.Activity;
import android.content.ComponentName;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.ShortcutInfo;
import android.content.pm.ShortcutManager;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.Icon;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;

/**
 * 1.24 (04.12.2026): один раз после обновления предлагаем положить 5 иконок разделов на рабочий стол
 * (Контакты, Карты, LURE, EYRIE, Обучение). Телефон спрашивает «Добавить?» про каждую — по очереди:
 * следующую просим, когда окно телефона закрылось (onResume). Папку Android создать не даёт.
 * Повторно открыть: ссылка eagles://icons.
 */
public class PinIconsActivity extends Activity {
    static final String PREF = "eg_icons", KEY = "asked_v1";
    private static final String[][] R_ = {
            {"kontakty", "Контакты", "RazdelKontaktyActivity"},
            {"karty", "Карты", "RazdelKartyActivity"},
            {"lure", "LURE", "RazdelLureActivity"},
            {"eyrie", "EYRIE", "RazdelEyrieActivity"},
            {"obuchenie", "Обучение", "RazdelObuchenieActivity"}};
    private static final int[] ICONS = {R.mipmap.ic_kontakty, R.mipmap.ic_karty, R.mipmap.ic_lure, R.mipmap.ic_eyrie, R.mipmap.ic_obuchenie};
    private int mNext = -1;
    private boolean mWaiting;

    /** true — показать окно (первый запуск после обновления на телефоне, где можно закреплять ярлыки). */
    static boolean shouldOffer(Activity a) {
        try {
            if (Build.VERSION.SDK_INT < 26) return false;
            SharedPreferences p = a.getSharedPreferences(PREF, MODE_PRIVATE);
            if (p.getBoolean(KEY, false)) return false;
            ShortcutManager sm = a.getSystemService(ShortcutManager.class);
            return sm != null && sm.isRequestPinShortcutSupported();
        } catch (Throwable t) { return false; }
    }

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        try { getSharedPreferences(PREF, MODE_PRIVATE).edit().putBoolean(KEY, true).apply(); } catch (Throwable ignored) { }
        if (Build.VERSION.SDK_INT < 26) { openEagles(); return; }
        float d = getResources().getDisplayMetrics().density;
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER);
        root.setBackgroundColor(Color.rgb(7, 7, 8));
        int pad = (int) (28 * d);
        root.setPadding(pad, pad, pad, pad);

        LinearLayout row = new LinearLayout(this);
        row.setGravity(Gravity.CENTER);
        for (int ic : ICONS) {
            ImageView v = new ImageView(this);
            v.setImageResource(ic);
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams((int) (52 * d), (int) (52 * d));
            lp.setMargins((int) (4 * d), 0, (int) (4 * d), 0);
            row.addView(v, lp);
        }
        root.addView(row);

        TextView t = new TextView(this);
        t.setText("Иконки разделов EAGLES");
        t.setTextColor(Color.rgb(255, 210, 63));
        t.setTextSize(22);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        t.setGravity(Gravity.CENTER);
        t.setPadding(0, (int) (24 * d), 0, (int) (10 * d));
        root.addView(t);

        TextView s = new TextView(this);
        s.setText("Положим на рабочий стол Контакты, Карты, LURE, EYRIE и Обучение. Каждая сразу открывает свой раздел.\n\nТелефон спросит «Добавить?» про каждую иконку — нажимай «Добавить». Чтобы собрать папку, перетащи одну иконку на другую.");
        s.setTextColor(Color.rgb(220, 214, 204));
        s.setTextSize(15);
        s.setGravity(Gravity.CENTER);
        s.setLineSpacing(0, 1.15f);
        root.addView(s);

        Button add = new Button(this);
        add.setText("Добавить иконки");
        add.setAllCaps(false);
        add.setTextSize(17);
        add.setTypeface(Typeface.DEFAULT_BOLD);
        add.setTextColor(Color.rgb(18, 14, 8));
        GradientDrawable g = new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
                new int[]{Color.rgb(255, 224, 138), Color.rgb(233, 162, 59)});
        g.setCornerRadius(28 * d);
        add.setBackground(g);
        LinearLayout.LayoutParams blp = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, (int) (56 * d));
        blp.setMargins(0, (int) (28 * d), 0, (int) (8 * d));
        root.addView(add, blp);
        add.setOnClickListener(v -> { mNext = 0; requestNext(); });

        Button later = new Button(this);
        later.setText("Не сейчас");
        later.setAllCaps(false);
        later.setTextSize(15);
        later.setTextColor(Color.rgb(163, 154, 140));
        later.setBackgroundColor(Color.TRANSPARENT);
        root.addView(later, new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, (int) (48 * d)));
        later.setOnClickListener(v -> openEagles());

        setContentView(root);
    }

    private void requestNext() {
        if (mNext < 0) return;
        if (mNext >= R_.length) { mNext = -1; openEagles(); return; }
        int i = mNext++;
        try {
            ShortcutManager sm = getSystemService(ShortcutManager.class);
            Intent in = new Intent(Intent.ACTION_MAIN)
                    .setComponent(new ComponentName(this, getPackageName() + "." + R_[i][2]))
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            ShortcutInfo si = new ShortcutInfo.Builder(this, "razdel_" + R_[i][0])
                    .setShortLabel(R_[i][1]).setLongLabel(R_[i][1])
                    .setIcon(Icon.createWithResource(this, ICONS[i]))
                    .setIntent(in).build();
            mWaiting = sm.requestPinShortcut(si, null);
            if (!mWaiting) requestNext();
        } catch (Throwable t) {
            requestNext();
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        // окно телефона «Добавить?» закрылось — просим следующую иконку
        if (mWaiting) { mWaiting = false; getWindow().getDecorView().postDelayed(this::requestNext, 350); }
    }

    private void openEagles() {
        try {
            startActivity(new Intent(this, EgLauncherActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        } catch (Throwable ignored) { }
        finish();
    }
}
