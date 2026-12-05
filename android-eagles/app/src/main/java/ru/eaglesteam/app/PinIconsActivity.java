package ru.eaglesteam.app;

import android.app.Activity;
import android.content.ComponentName;
import android.content.Intent;
import android.content.pm.ShortcutInfo;
import android.content.pm.ShortcutManager;
import android.graphics.drawable.Icon;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.widget.Toast;

/**
 * 1.25 (05.12.2026): на рабочем столе одна иконка EAGLES. Иконку нужного раздела человек добавляет сам из Профиля:
 * ссылка eagles://icons?s=karty (kontakty | karty | lure | eyrie | obuchenie) → телефон спрашивает «Добавить на главный экран?».
 * Окна со всеми 5 иконками сразу больше нет. Без параметра s просто открывается EAGLES.
 */
public class PinIconsActivity extends Activity {
    private static final String[][] R_ = {
            {"kontakty", "Контакты", "RazdelKontaktyActivity"},
            {"karty", "Карты", "RazdelKartyActivity"},
            {"lure", "LURE", "RazdelLureActivity"},
            {"eyrie", "EYRIE", "RazdelEyrieActivity"},
            {"obuchenie", "Обучение", "RazdelObuchenieActivity"}};
    private static final int[] ICONS = {R.mipmap.ic_kontakty, R.mipmap.ic_karty, R.mipmap.ic_lure, R.mipmap.ic_eyrie, R.mipmap.ic_obuchenie};

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        String s = null;
        try { Uri u = getIntent().getData(); if (u != null) s = u.getQueryParameter("s"); } catch (Throwable ignored) { }
        int i = -1;
        for (int k = 0; k < R_.length; k++) if (R_[k][0].equals(s)) i = k;
        if (i < 0) { openEagles(); return; }
        try {
            if (Build.VERSION.SDK_INT < 26) { toast("На этом телефоне иконку добавить нельзя"); finish(); return; }
            ShortcutManager sm = getSystemService(ShortcutManager.class);
            if (sm == null || !sm.isRequestPinShortcutSupported()) { toast("Этот телефон не даёт добавлять иконки. Зажми EAGLES на рабочем столе."); finish(); return; }
            String id = "razdel_" + R_[i][0];
            for (ShortcutInfo p : sm.getPinnedShortcuts()) if (id.equals(p.getId())) { toast("Иконка «" + R_[i][1] + "» уже на рабочем столе"); finish(); return; }
            Intent in = new Intent(Intent.ACTION_MAIN)
                    .setComponent(new ComponentName(this, getPackageName() + "." + R_[i][2]))
                    .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            ShortcutInfo si = new ShortcutInfo.Builder(this, id)
                    .setShortLabel(R_[i][1]).setLongLabel(R_[i][1])
                    .setIcon(Icon.createWithResource(this, ICONS[i]))
                    .setIntent(in).build();
            if (!sm.requestPinShortcut(si, null)) toast("Не получилось добавить иконку");
        } catch (Throwable t) {
            toast("Не получилось добавить иконку");
        }
        finish();
    }

    private void toast(String m) { try { Toast.makeText(this, m, Toast.LENGTH_LONG).show(); } catch (Throwable ignored) { } }

    private void openEagles() {
        try { startActivity(new Intent(this, EgLauncherActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (Throwable ignored) { }
        finish();
    }
}
