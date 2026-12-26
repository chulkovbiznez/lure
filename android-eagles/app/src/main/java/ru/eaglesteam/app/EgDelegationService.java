package ru.eaglesteam.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Intent;
import android.media.AudioAttributes;
import android.net.Uri;
import android.os.Build;
import com.google.androidbrowserhelper.trusted.DelegationService;
import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** EAGLES 1.2.
 *  1) Уведомления сайта сразу со звуком и ПОВЕРХ экрана: категорию (например «Общие») создаём заранее с высокой важностью.
 *  2) Звонок EYE (заголовок начинается с 📞): своя категория «Звонки EYE» с мелодией звонка, звук идёт по кругу (до ответа,
 *     до «Пропущенный звонок» или 50 с), кнопки «Сбросить» и «Принять». */
public class EgDelegationService extends DelegationService {
  static final String CALL_CH = "eye_calls_v2"; // 1.11: своя мелодия EYE (res/raw/eye_ring.ogg); звук канала менять нельзя, поэтому новый id
  static final String MSG_CH = "eagles_msgs_v2";
  static final String REM_CH = "eagles_rem_v2";  // 1.17: v2 — новый канал, v1 удаляется   // 1.15: будильник Карт (тред «Сделать напоминания-будильник в Картах»)
  private static final Pattern CALLER = Pattern.compile("call-(\\d{1,12})");

  @Override
  public boolean onNotifyNotificationWithChannel(String platformTag, int platformId, Notification notification, String channelName) {
    // EAGLES 1.27: only opt-in EYE chat messages, not calls, reminders, or partner events.
    if (notification == null || notification.extras == null) return true;
    CharSequence title = notification.extras.getCharSequence(Notification.EXTRA_TITLE);
    if (title == null || !title.toString().startsWith("EYE · Новое сообщение")) return true;
    NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
    if (nm == null || !nm.areNotificationsEnabled()) return true;
    try {
      Notification.Builder b = Notification.Builder.recoverBuilder(this, notification);
      if (Build.VERSION.SDK_INT >= 26) {
        final String id = "eye_messages_v3";
        if (nm.getNotificationChannel(id) == null) {
          NotificationChannel channel = new NotificationChannel(id, "Новые сообщения EYE", NotificationManager.IMPORTANCE_HIGH);
          channel.setDescription("Сообщения личных чатов EYE");
          channel.enableVibration(true);
          channel.setVibrationPattern(new long[]{0, 180, 90, 180});
          channel.setSound(android.provider.Settings.System.DEFAULT_NOTIFICATION_URI,
            new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_NOTIFICATION).build());
          channel.setShowBadge(true);
          channel.setLockscreenVisibility(Notification.VISIBILITY_PRIVATE);
          nm.createNotificationChannel(channel);
        }
        b.setChannelId(id);
      } else {
        b.setPriority(Notification.PRIORITY_HIGH).setDefaults(Notification.DEFAULT_SOUND | Notification.DEFAULT_VIBRATE);
      }
      b.setSmallIcon(R.drawable.ic_notify).setCategory(Notification.CATEGORY_MESSAGE)
       .setVisibility(Notification.VISIBILITY_PRIVATE).setAutoCancel(true).setOnlyAlertOnce(false);
      if (Build.VERSION.SDK_INT >= 26) b.setGroupAlertBehavior(Notification.GROUP_ALERT_ALL);
      nm.notify(platformTag, platformId, b.build());
    } catch (Exception e) { android.util.Log.w("EAGLES", "EYE message notification failed", e); }
    return true;
  }

  // 1.18: страница Карт закрыла уведомление будильника (кнопка «Выключить» на сайте) — глушим звук
  @Override
  public void onCancelNotification(String platformTag, int platformId) {
    try { if (platformTag != null && platformTag.contains("rem-")) AlarmService.stop(this); } catch (Exception ignored) { }
    super.onCancelNotification(platformTag, platformId);
  }

  private boolean postCall(NotificationManager nm, String tag, int id, Notification n) {
    if (nm.getNotificationChannel(CALL_CH) == null) {
      try { nm.deleteNotificationChannel("eye_calls_v1"); } catch (Exception ignored) { }
      NotificationChannel ch = new NotificationChannel(CALL_CH, "Звонки EYE", NotificationManager.IMPORTANCE_HIGH);
      Uri ring = Uri.parse("android.resource://" + getPackageName() + "/" + R.raw.eye_ring);
      ch.setSound(ring, new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_NOTIFICATION_RINGTONE)
          .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build());
      ch.enableVibration(true);
      ch.setVibrationPattern(new long[] {0, 800, 600, 800, 600, 800});
      ch.setLockscreenVisibility(Notification.VISIBILITY_PUBLIC);
      nm.createNotificationChannel(ch);
    }
    Notification.Builder b = Notification.Builder.recoverBuilder(this, n)
        .setChannelId(CALL_CH).setCategory(Notification.CATEGORY_CALL).setTimeoutAfter(50000)
        .setVisibility(Notification.VISIBILITY_PUBLIC).setAutoCancel(true);
    Matcher m = CALLER.matcher(tag == null ? "" : tag);
    String caller = null;
    while (m.find()) caller = m.group(1);
    if (caller != null && Build.VERSION.SDK_INT >= 31) {
      // 1.12: настоящие кнопки звонка Android — круглые зелёная и красная трубки (CallStyle).
      try {
        CharSequence t = n.extras != null ? n.extras.getCharSequence(Notification.EXTRA_TITLE) : null;
        String name = t == null ? "EYE" : t.toString().replace("📞", "").trim();
        if (name.isEmpty()) name = "EYE";
        android.app.Person who = new android.app.Person.Builder().setName(name).setImportant(true).build();
        Notification.Builder cb = Notification.Builder.recoverBuilder(this, n)
            .setChannelId(CALL_CH).setCategory(Notification.CATEGORY_CALL).setTimeoutAfter(50000)
            .setVisibility(Notification.VISIBILITY_PUBLIC).setAutoCancel(true).setActions();
        cb.setStyle(Notification.CallStyle.forIncomingCall(who, act("decl", tag, id, caller, 1), act("ans", tag, id, caller, 2)));
        Intent fs = new Intent(Intent.ACTION_VIEW, Uri.parse("https://app.eaglesteam.ru/chat.html?to=" + caller))
            .setClass(this, EgLauncherActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        cb.setFullScreenIntent(PendingIntent.getActivity(this, caller.hashCode() * 4 + 3, fs,
            PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE), true);
        Notification out = cb.build();
        out.flags |= Notification.FLAG_INSISTENT;
        nm.notify(tag, id, out);
        if (posted(nm, tag, id)) return true;
      } catch (Exception ignored) { }
    }
    if (caller != null) {
      b.setActions();
      b.addAction(new Notification.Action.Builder(null, "❌ Сбросить", act("decl", tag, id, caller, 1)).build());
      b.addAction(new Notification.Action.Builder(null, "✅ Принять", act("ans", tag, id, caller, 2)).build());
    }
    Notification out = b.build();
    out.flags |= Notification.FLAG_INSISTENT;
    nm.notify(tag, id, out);
    return true;
  }

  /** Система могла молча отклонить уведомление о звонке — тогда покажем запасной вариант с обычными кнопками. */
  private static boolean posted(NotificationManager nm, String tag, int id) {
    try {
      for (android.service.notification.StatusBarNotification sb : nm.getActiveNotifications()) {
        if (sb.getId() == id && (tag == null ? sb.getTag() == null : tag.equals(sb.getTag()))) return true;
      }
    } catch (Exception ignored) { }
    return false;
  }

  /** 1.14: кнопка звонка сразу открывает EAGLES на /chat.html?to=ID&eyeans=ID (или eyedecl=ID), без промежуточного экрана —
   *  на Samsung с кнопками CallStyle промежуточный экран не запускал приложение. Уведомление гасит EgLauncherActivity. */
  private PendingIntent act(String a, String tag, int id, String caller, int rq) {
    String q = "ans".equals(a) ? "eyeans" : "eyedecl";
    Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse("https://app.eaglesteam.ru/chat.html?to=" + caller + "&" + q + "=" + caller))
        .setClass(this, EgLauncherActivity.class)
        .putExtra("egCallTag", tag).putExtra("egCallId", id)
        .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
    int fl = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0);
    return PendingIntent.getActivity(this, (caller.hashCode() * 4) + rq, i, fl);
  }
}
