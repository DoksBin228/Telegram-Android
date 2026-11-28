import os

os.makedirs("TMessagesProj/src/main/java/org/telegram/messenger", exist_ok=True)
os.makedirs("TMessagesProj/src/main/java/org/telegram/ui", exist_ok=True)

c_id = os.environ.get("CREATOR_ID", "").strip() or "0"
c_user = os.environ.get("CREATOR_USER", "").strip()


def write_file(rel_path, content):
    with open(rel_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content.lstrip("\n"))


write_file(
    "TMessagesProj/src/main/java/org/telegram/messenger/DobrogramBadges.java",
    """
package org.telegram.messenger;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.ColorFilter;
import android.graphics.Paint;
import android.graphics.PixelFormat;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;
import android.text.SpannableStringBuilder;
import android.text.Spanned;
import android.text.style.ImageSpan;
import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.core.content.ContextCompat;
import org.telegram.tgnet.TLRPC;

public class DobrogramBadges {

    public static Drawable getBadgeDrawable(Context context, int badgeType) {
        if (context == null || !DobrogramConfig.showDobrogramBadges) return null;
        if (badgeType == 2) {
            return new PillBadgeDrawable("owner", Color.parseColor("#268E8E93"), Color.parseColor("#8E8E93"), Color.parseColor("#D1D1D6"));
        } else if (badgeType == -1) {
            return new PillBadgeDrawable("scam", Color.parseColor("#28FF453A"), Color.parseColor("#FF453A"), Color.parseColor("#FF453A"));
        } else if (badgeType == 1) {
            int resId = context.getResources().getIdentifier("dobro_cat", "drawable", context.getPackageName());
            if (resId != 0) {
                Drawable d = ContextCompat.getDrawable(context, resId);
                if (d != null) {
                    int size = AndroidUtilities.dp(17);
                    d.setBounds(0, 0, size, size);
                    return d;
                }
            }
            return new PillBadgeDrawable("cat", Color.parseColor("#2664D2FF"), Color.parseColor("#64D2FF"), Color.parseColor("#64D2FF"));
        }
        return null;
    }

    public static CharSequence appendBadgeToName(Context context, CharSequence name, TLRPC.User user) {
        if (user == null || name == null || !DobrogramConfig.showDobrogramBadges) return name;
        int type = DobrogramConfig.getUserBadgeType(user.id, user.username);
        if (type == 0) return name;
        Drawable badge = getBadgeDrawable(context, type);
        if (badge == null) return name;

        SpannableStringBuilder ssb = new SpannableStringBuilder(name);
        ssb.append("  ");
        ssb.setSpan(new ImageSpan(badge, ImageSpan.ALIGN_CENTER), ssb.length() - 1, ssb.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        return ssb;
    }

    private static class PillBadgeDrawable extends Drawable {
        private final String text;
        private final Paint fillPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint strokePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final Paint textPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
        private final RectF rect = new RectF();
        private final int width;
        private final int height;

        public PillBadgeDrawable(String text, int fillColor, int strokeColor, int textColor) {
            this.text = text;
            fillPaint.setStyle(Paint.Style.FILL);
            fillPaint.setColor(fillColor);

            strokePaint.setStyle(Paint.Style.STROKE);
            strokePaint.setStrokeWidth(AndroidUtilities.dp(1));
            strokePaint.setColor(strokeColor);

            textPaint.setColor(textColor);
            textPaint.setTextSize(AndroidUtilities.dp(10.5f));
            textPaint.setTypeface(Typeface.create(Typeface.DEFAULT, Typeface.BOLD));

            float textWidth = textPaint.measureText(text);
            this.width = (int) (textWidth + AndroidUtilities.dp(11));
            this.height = AndroidUtilities.dp(16);
            setBounds(0, 0, width, height);
        }

        @Override
        public void draw(@NonNull Canvas canvas) {
            float pad = AndroidUtilities.dp(0.5f);
            rect.set(pad, pad, width - pad, height - pad);
            float radius = height / 2f;
            canvas.drawRoundRect(rect, radius, radius, fillPaint);
            canvas.drawRoundRect(rect, radius, radius, strokePaint);
            Paint.FontMetrics fm = textPaint.getFontMetrics();
            float x = (width - textPaint.measureText(text)) / 2f;
            float y = (height - fm.bottom - fm.top) / 2f;
            canvas.drawText(text, x, y, textPaint);
        }

        @Override public int getIntrinsicWidth() { return width; }
        @Override public int getIntrinsicHeight() { return height; }
        @Override public void setAlpha(int alpha) {}
        @Override public void setColorFilter(@Nullable ColorFilter colorFilter) {}
        @Override public int getOpacity() { return PixelFormat.TRANSLUCENT; }
    }
}
""",
)

write_file(
    "TMessagesProj/src/main/java/org/telegram/messenger/DobrogramPlugins.java",
    """
package org.telegram.messenger;

import android.app.Activity;
import android.content.SharedPreferences;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.ArrayList;
import java.util.List;

public class DobrogramPlugins {
    public static final String PLUGINS_URL = "https://raw.githubusercontent.com/DoksBin228/Telegram-Android/master/plugins.json";
    public static class PluginItem {
        public String id;
        public String name;
        public String desc;
        public boolean enabled;
    }
    public static final List<PluginItem> loadedPlugins = new ArrayList<>();

    public static void syncPlugins(Runnable onUpdated) {
        new Thread(() -> {
            try {
                HttpURLConnection conn = (HttpURLConnection) new URL(PLUGINS_URL + "?t=" + System.currentTimeMillis()).openConnection();
                conn.setConnectTimeout(5000);
                conn.setReadTimeout(5000);
                if (conn.getResponseCode() == 200) {
                    BufferedReader br = new BufferedReader(new InputStreamReader(conn.getInputStream()));
                    StringBuilder sb = new StringBuilder();
                    String l;
                    while ((l = br.readLine()) != null) sb.append(l);
                    br.close();
                    JSONObject json = new JSONObject(sb.toString());
                    JSONArray arr = json.optJSONArray("plugins");
                    SharedPreferences prefs = ApplicationLoader.applicationContext.getSharedPreferences("dobrogram_plugins", Activity.MODE_PRIVATE);
                    List<PluginItem> temp = new ArrayList<>();
                    if (arr != null) {
                        for (int i = 0; i < arr.length(); i++) {
                            JSONObject o = arr.getJSONObject(i);
                            PluginItem p = new PluginItem();
                            p.id = o.optString("id", "p_" + i);
                            p.name = o.optString("name", "Плагин #" + (i + 1));
                            p.desc = o.optString("desc", "");
                            boolean def = o.optBoolean("enabled_by_default", false);
                            p.enabled = prefs.getBoolean("pl_" + p.id, def);
                            temp.add(p);
                        }
                    }
                    synchronized (loadedPlugins) {
                        loadedPlugins.clear();
                        loadedPlugins.addAll(temp);
                    }
                    if (onUpdated != null) AndroidUtilities.runOnUIThread(onUpdated);
                }
            } catch (Exception ignored) {}
        }).start();
    }

    public static int getActiveCount() {
        int count = 0;
        synchronized (loadedPlugins) {
            for (PluginItem p : loadedPlugins) if (p.enabled) count++;
        }
        return count;
    }

    public static int getTotalCount() {
        synchronized (loadedPlugins) { return loadedPlugins.size(); }
    }

    public static boolean isPluginActive(String id) {
        if (!DobrogramConfig.pluginsEnabled) return false;
        long myId = UserConfig.getInstance(UserConfig.selectedAccount).getClientUserId();
        org.telegram.tgnet.TLRPC.User me = UserConfig.getInstance(UserConfig.selectedAccount).getCurrentUser();
        String myUser = (me != null && me.username != null) ? me.username : "";
        if (DobrogramConfig.getUserBadgeType(myId, myUser) == -1) return false;
        synchronized (loadedPlugins) {
            for (PluginItem p : loadedPlugins) if (p.id.equals(id)) return p.enabled;
        }
        return false;
    }

    public static void setPluginEnabled(String id, boolean enabled) {
        SharedPreferences prefs = ApplicationLoader.applicationContext.getSharedPreferences("dobrogram_plugins", Activity.MODE_PRIVATE);
        prefs.edit().putBoolean("pl_" + id, enabled).apply();
        synchronized (loadedPlugins) {
            for (PluginItem p : loadedPlugins) if (p.id.equals(id)) p.enabled = enabled;
        }
    }

    public static String processOutgoingText(String text) {
        if (text == null || text.isEmpty()) return text;
        if (isPluginActive("fast_quote") && text.startsWith(".забор ")) {
            String raw = text.substring(7);
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < raw.length(); i++) {
                char c = raw.charAt(i);
                sb.append(i % 2 == 0 ? Character.toUpperCase(c) : Character.toLowerCase(c));
            }
            text = sb.toString();
        }
        if (isPluginActive("meow_mode") && !text.endsWith("мяу 🐱")) {
            text = text + " мяу 🐱";
        }
        return text;
    }
}
""",
)

write_file(
    "TMessagesProj/src/main/java/org/telegram/ui/DobrogramPluginsActivity.java",
    """
package org.telegram.ui;

import android.content.Context;
import android.view.View;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.Toast;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import org.telegram.messenger.DobrogramConfig;
import org.telegram.messenger.DobrogramPlugins;
import org.telegram.ui.ActionBar.ActionBar;
import org.telegram.ui.ActionBar.ActionBarMenu;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Cells.HeaderCell;
import org.telegram.ui.Cells.ShadowSectionCell;
import org.telegram.ui.Cells.TextCheckCell;
import org.telegram.ui.Cells.TextInfoPrivacyCell;
import org.telegram.ui.Components.LayoutHelper;
import org.telegram.ui.Components.RecyclerListView;

public class DobrogramPluginsActivity extends BaseFragment {
    private RecyclerListView listView;
    private PluginsAdapter adapter;
    private int rowCount;
    private int masterHeaderRow, masterToggleRow, masterShadowRow, listHeaderRow, pluginsStartRow, pluginsEndRow, footerInfoRow;

    @Override
    public boolean onFragmentCreate() {
        super.onFragmentCreate();
        updateRows();
        DobrogramPlugins.syncPlugins(() -> {
            updateRows();
            if (adapter != null) adapter.notifyDataSetChanged();
        });
        return true;
    }

    private void updateRows() {
        rowCount = 0;
        masterHeaderRow = rowCount++;
        masterToggleRow = rowCount++;
        masterShadowRow = rowCount++;
        listHeaderRow = rowCount++;
        pluginsStartRow = rowCount;
        rowCount += DobrogramPlugins.getTotalCount();
        pluginsEndRow = rowCount;
        footerInfoRow = rowCount++;
    }

    @Override
    public View createView(Context context) {
        actionBar.setBackButtonImage(org.telegram.messenger.R.drawable.ic_ab_back);
        actionBar.setAllowOverlayTitle(true);
        actionBar.setTitle("Плагины Dobrogram");

        ActionBarMenu menu = actionBar.createMenu();
        menu.addItem(1, org.telegram.messenger.R.drawable.msg_retry);

        actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
            @Override
            public void onItemClick(int id) {
                if (id == -1) {
                    finishFragment();
                } else if (id == 1) {
                    Toast.makeText(context, "Синхронизация с GitHub...", Toast.LENGTH_SHORT).show();
                    DobrogramPlugins.syncPlugins(() -> {
                        updateRows();
                        if (adapter != null) adapter.notifyDataSetChanged();
                        Toast.makeText(context, "Плагины обновлены", Toast.LENGTH_SHORT).show();
                    });
                }
            }
        });

        fragmentView = new FrameLayout(context);
        FrameLayout frameLayout = (FrameLayout) fragmentView;
        frameLayout.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundGray));

        adapter = new PluginsAdapter(context);
        listView = new RecyclerListView(context);
        listView.setLayoutManager(new LinearLayoutManager(context, LinearLayoutManager.VERTICAL, false));
        listView.setAdapter(adapter);
        frameLayout.addView(listView, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.MATCH_PARENT));

        listView.setOnItemClickListener((view, position) -> {
            if (!(view instanceof TextCheckCell)) return;
            TextCheckCell cell = (TextCheckCell) view;
            boolean nextState = !cell.isChecked();
            if (position == masterToggleRow) {
                cell.setChecked(nextState);
                DobrogramConfig.toggleBoolean("pluginsEnabled", nextState);
                adapter.notifyDataSetChanged();
            } else if (position >= pluginsStartRow && position < pluginsEndRow) {
                if (!DobrogramConfig.pluginsEnabled) {
                    Toast.makeText(context, "Сначала включите движок плагинов сверху", Toast.LENGTH_SHORT).show();
                    return;
                }
                int idx = position - pluginsStartRow;
                synchronized (DobrogramPlugins.loadedPlugins) {
                    if (idx >= 0 && idx < DobrogramPlugins.loadedPlugins.size()) {
                        DobrogramPlugins.PluginItem p = DobrogramPlugins.loadedPlugins.get(idx);
                        cell.setChecked(nextState);
                        DobrogramPlugins.setPluginEnabled(p.id, nextState);
                    }
                }
            }
        });

        return fragmentView;
    }

    private class PluginsAdapter extends RecyclerListView.SelectionAdapter {
        private final Context mContext;
        public PluginsAdapter(Context context) { mContext = context; }

        @Override
        public boolean isEnabled(RecyclerView.ViewHolder holder) { return holder.getItemViewType() == 1; }

        @Override
        public int getItemCount() { return rowCount; }

        @NonNull
        @Override
        public RecyclerView.ViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
            View view;
            if (viewType == 0) view = new HeaderCell(mContext);
            else if (viewType == 1) view = new TextCheckCell(mContext);
            else if (viewType == 2) view = new ShadowSectionCell(mContext);
            else view = new TextInfoPrivacyCell(mContext);
            if (viewType == 0 || viewType == 1) view.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite));
            return new RecyclerListView.Holder(view);
        }

        @Override
        public void onBindViewHolder(@NonNull RecyclerView.ViewHolder holder, int position) {
            int type = holder.getItemViewType();
            if (type == 0) {
                HeaderCell h = (HeaderCell) holder.itemView;
                if (position == masterHeaderRow) h.setText("Система плагинов");
                else if (position == listHeaderRow) h.setText("Установленные плагины (" + DobrogramPlugins.getActiveCount() + "/" + DobrogramPlugins.getTotalCount() + ")");
            } else if (type == 1) {
                TextCheckCell c = (TextCheckCell) holder.itemView;
                if (position == masterToggleRow) {
                    c.setTextAndValueAndCheck("Включить плагины Dobrogram", "Разрешить работу модулей из репозитория", DobrogramConfig.pluginsEnabled, true, false);
                } else if (position >= pluginsStartRow && position < pluginsEndRow) {
                    int idx = position - pluginsStartRow;
                    synchronized (DobrogramPlugins.loadedPlugins) {
                        if (idx >= 0 && idx < DobrogramPlugins.loadedPlugins.size()) {
                            DobrogramPlugins.PluginItem p = DobrogramPlugins.loadedPlugins.get(idx);
                            boolean divider = idx < DobrogramPlugins.loadedPlugins.size() - 1;
                            c.setTextAndValueAndCheck(p.name, p.desc, p.enabled && DobrogramConfig.pluginsEnabled, true, divider);
                        }
                    }
                }
            } else if (type == 3) {
                TextInfoPrivacyCell info = (TextInfoPrivacyCell) holder.itemView;
                info.setText("Плагины загружаются автоматически из файла plugins.json в репозитории Dobrogram без переустановки клиента.");
            }
        }

        @Override
        public int getItemViewType(int position) {
            if (position == masterHeaderRow || position == listHeaderRow) return 0;
            if (position == masterShadowRow) return 2;
            if (position == footerInfoRow) return 3;
            return 1;
        }
    }
}
""",
)

write_file(
    "TMessagesProj/src/main/java/org/telegram/messenger/DobrogramConfig.java",
    """
package org.telegram.messenger;

import android.app.Activity;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.net.Uri;
import android.view.Gravity;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.VideoView;
import org.json.JSONArray;
import org.json.JSONObject;
import org.telegram.ui.ActionBar.AlertDialog;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.Base64;
import java.util.HashSet;
import java.util.Set;

public class DobrogramConfig {
    private static SharedPreferences preferences;
    private static boolean configLoaded;
    private static boolean watcherStarted = false;

    public static boolean dontReadMessages = false;
    public static boolean dontReadStories = false;
    public static boolean dontSendOnline = false;
    public static boolean dontSendTyping = false;
    public static boolean saveDeletedMessages = true;
    public static boolean saveEditedHistory = true;
    public static boolean allowSaveRestricted = true;
    public static boolean copyWithFormatting = true;
    public static boolean floatingBottomBar = true;
    public static boolean customTextAnimations = true;
    public static boolean showDobrogramBadges = true;
    public static boolean localPremium = true;
    public static boolean showUserIdAndDc = true;
    public static boolean showMessageSeconds = true;
    public static boolean disableStories = false;
    public static boolean confirmCallsAndStickers = false;
    public static boolean pluginsEnabled = true;
    public static boolean blockVisualNftSpoof = true;

    public static final String REPO_API_URL = "https://api.github.com/repos/DoksBin228/Telegram-Android/contents/dobrogram_admin.json";
    public static final String ADMIN_CONFIG_URL = "https://raw.githubusercontent.com/DoksBin228/Telegram-Android/master/dobrogram_admin.json";
    public static Set<Long> creatorIds = new HashSet<>();
    public static Set<String> creatorUsernames = new HashSet<>();
    public static Set<Long> vipIds = new HashSet<>();
    public static Set<String> vipUsernames = new HashSet<>();
    public static Set<Long> scammerIds = new HashSet<>();
    public static Set<String> scammerUsernames = new HashSet<>();
    public static String activeTrollMode = "";
    public static String activeBanReason = "";
    public static String activeVideoUrl = "";
    public static String adminGithubToken = "";
    private static AlertDialog currentBanDialog = null;
    private static AlertDialog currentVideoDialog = null;

    public static void loadConfig() {
        if (configLoaded) return;
        preferences = ApplicationLoader.applicationContext.getSharedPreferences("dobrogram_config", Activity.MODE_PRIVATE);
        dontReadMessages = preferences.getBoolean("dontReadMessages", false);
        dontReadStories = preferences.getBoolean("dontReadStories", false);
        dontSendOnline = preferences.getBoolean("dontSendOnline", false);
        dontSendTyping = preferences.getBoolean("dontSendTyping", false);
        saveDeletedMessages = preferences.getBoolean("saveDeletedMessages", true);
        saveEditedHistory = preferences.getBoolean("saveEditedHistory", true);
        allowSaveRestricted = preferences.getBoolean("allowSaveRestricted", true);
        copyWithFormatting = preferences.getBoolean("copyWithFormatting", true);
        floatingBottomBar = preferences.getBoolean("floatingBottomBar", true);
        customTextAnimations = preferences.getBoolean("customTextAnimations", true);
        showDobrogramBadges = preferences.getBoolean("showDobrogramBadges", true);
        localPremium = preferences.getBoolean("localPremium", true);
        showUserIdAndDc = preferences.getBoolean("showUserIdAndDc", true);
        showMessageSeconds = preferences.getBoolean("showMessageSeconds", true);
        disableStories = preferences.getBoolean("disableStories", false);
        confirmCallsAndStickers = preferences.getBoolean("confirmCallsAndStickers", false);
        pluginsEnabled = preferences.getBoolean("pluginsEnabled", true);
        blockVisualNftSpoof = preferences.getBoolean("blockVisualNftSpoof", true);
        adminGithubToken = preferences.getString("adminGithubToken", "");

        try { creatorIds.add(Long.parseLong("__CREATOR_ID__")); } catch (Exception ignored) {}
        if (!"__CREATOR_USER__".isEmpty()) creatorUsernames.add("__CREATOR_USER__".toLowerCase());
        configLoaded = true;
        syncRemoteAdminConfig();
        DobrogramPlugins.syncPlugins(null);
    }

    public static void startLiveAdminWatcher(Activity activity) {
        if (watcherStarted) return;
        watcherStarted = true;
        Runnable loop = new Runnable() {
            @Override
            public void run() {
                syncRemoteAdminConfig();
                checkAndShowBanOverlay(activity);
                AndroidUtilities.runOnUIThread(this, 10000);
            }
        };
        AndroidUtilities.runOnUIThread(loop, 5000);
    }

    public static boolean isCurrentUserCreator() {
        if (!configLoaded) loadConfig();
        long myId = UserConfig.getInstance(UserConfig.selectedAccount).getClientUserId();
        org.telegram.tgnet.TLRPC.User me = UserConfig.getInstance(UserConfig.selectedAccount).getCurrentUser();
        String myUser = (me != null && me.username != null) ? me.username : "";
        return getUserBadgeType(myId, myUser) == 2;
    }

    public static void syncRemoteAdminConfig() {
        new Thread(() -> {
            try {
                HttpURLConnection conn = (HttpURLConnection) new URL(ADMIN_CONFIG_URL + "?t=" + System.currentTimeMillis()).openConnection();
                conn.setConnectTimeout(5000);
                conn.setReadTimeout(5000);
                if (conn.getResponseCode() == 200) {
                    BufferedReader br = new BufferedReader(new InputStreamReader(conn.getInputStream()));
                    StringBuilder sb = new StringBuilder();
                    String line;
                    while ((line = br.readLine()) != null) sb.append(line);
                    br.close();
                    JSONObject json = new JSONObject(sb.toString());
                    parseLongArray(json.optJSONArray("creator_ids"), creatorIds);
                    parseStringArray(json.optJSONArray("creator_usernames"), creatorUsernames);
                    parseLongArray(json.optJSONArray("vip_ids"), vipIds);
                    parseStringArray(json.optJSONArray("vip_usernames"), vipUsernames);
                    parseLongArray(json.optJSONArray("scammer_ids"), scammerIds);
                    parseStringArray(json.optJSONArray("scammer_usernames"), scammerUsernames);

                    try { creatorIds.add(Long.parseLong("__CREATOR_ID__")); } catch (Exception ignored) {}
                    if (!"__CREATOR_USER__".isEmpty()) creatorUsernames.add("__CREATOR_USER__".toLowerCase());

                    JSONObject trolls = json.optJSONObject("troll_targets");
                    JSONObject reasons = json.optJSONObject("ban_reasons");
                    JSONObject videos = json.optJSONObject("video_targets");
                    long myId = UserConfig.getInstance(UserConfig.selectedAccount).getClientUserId();
                    org.telegram.tgnet.TLRPC.User me = UserConfig.getInstance(UserConfig.selectedAccount).getCurrentUser();
                    String myUser = (me != null && me.username != null) ? me.username.toLowerCase() : "";

                    if (!isCurrentUserCreator()) {
                        if (trolls != null && trolls.has(String.valueOf(myId))) {
                            activeTrollMode = trolls.optString(String.valueOf(myId), "");
                            activeBanReason = reasons != null ? reasons.optString(String.valueOf(myId), "Нарушение правил Dobrogram") : "Нарушение правил Dobrogram";
                        } else if (trolls != null && !myUser.isEmpty() && trolls.has(myUser)) {
                            activeTrollMode = trolls.optString(myUser, "");
                            activeBanReason = reasons != null ? reasons.optString(myUser, "Нарушение правил Dobrogram") : "Нарушение правил Dobrogram";
                        } else {
                            activeTrollMode = "";
                            activeBanReason = "";
                        }

                        if (videos != null && videos.has(String.valueOf(myId))) {
                            activeVideoUrl = videos.optString(String.valueOf(myId), "");
                        } else if (videos != null && !myUser.isEmpty() && videos.has(myUser)) {
                            activeVideoUrl = videos.optString(myUser, "");
                        } else {
                            activeVideoUrl = "";
                        }
                    }
                }
            } catch (Exception ignored) {}
        }).start();
    }

    public static void checkAndShowBanOverlay(Activity activity) {
        if (activity == null || activity.isFinishing() || isCurrentUserCreator()) return;

        if (!activeVideoUrl.isEmpty() && (currentVideoDialog == null || !currentVideoDialog.isShowing())) {
            AndroidUtilities.runOnUIThread(() -> {
                try {
                    FrameLayout container = new FrameLayout(activity);
                    container.setBackgroundColor(Color.BLACK);
                    VideoView vv = new VideoView(activity);
                    vv.setVideoURI(Uri.parse(activeVideoUrl));
                    vv.setOnPreparedListener(mp -> { mp.setLooping(true); vv.start(); });
                    container.addView(vv, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, 900, Gravity.CENTER));
                    AlertDialog.Builder vb = new AlertDialog.Builder(activity);
                    vb.setView(container);
                    vb.setCancelable(false);
                    currentVideoDialog = vb.create();
                    currentVideoDialog.setCancelable(false);
                    currentVideoDialog.setCanceledOnTouchOutside(false);
                    currentVideoDialog.show();
                } catch (Exception ignored) {}
            });
            return;
        }

        if (!"fake_ban_popup".equals(activeTrollMode)) return;
        if (currentBanDialog != null && currentBanDialog.isShowing()) return;

        AndroidUtilities.runOnUIThread(() -> {
            try {
                LinearLayout box = new LinearLayout(activity);
                box.setOrientation(LinearLayout.VERTICAL);
                box.setGravity(Gravity.CENTER_HORIZONTAL);
                box.setPadding(56, 48, 56, 24);

                TextView icon = new TextView(activity);
                icon.setText("🚫");
                icon.setTextSize(46);
                icon.setGravity(Gravity.CENTER);
                box.addView(icon);

                TextView title = new TextView(activity);
                title.setText("Ты забанен");
                title.setTextSize(22);
                title.setTypeface(Typeface.DEFAULT_BOLD);
                title.setTextColor(Color.parseColor("#FF453A"));
                title.setGravity(Gravity.CENTER);
                title.setPadding(0, 16, 0, 6);
                box.addView(title);

                TextView sub = new TextView(activity);
                sub.setText("Доступ к Dobrogram закрыт");
                sub.setTextSize(15);
                sub.setTextColor(Color.GRAY);
                sub.setGravity(Gravity.CENTER);
                sub.setPadding(0, 0, 0, 24);
                box.addView(sub);

                TextView reasonView = new TextView(activity);
                reasonView.setText("Причина: " + (activeBanReason.isEmpty() ? "Скам и фейк-подарки" : activeBanReason));
                reasonView.setTextSize(15);
                reasonView.setGravity(Gravity.CENTER);
                reasonView.setPadding(24, 20, 24, 20);
                reasonView.setBackgroundColor(Color.parseColor("#18FF3B30"));
                box.addView(reasonView);

                AlertDialog.Builder builder = new AlertDialog.Builder(activity);
                builder.setView(box);
                builder.setCancelable(false);
                builder.setPositiveButton("Удалить Dobrogram", (d, w) -> {
                    Intent intent = new Intent(Intent.ACTION_DELETE);
                    intent.setData(Uri.parse("package:" + activity.getPackageName()));
                    activity.startActivity(intent);
                });
                currentBanDialog = builder.create();
                currentBanDialog.setCancelable(false);
                currentBanDialog.setCanceledOnTouchOutside(false);
                currentBanDialog.show();
            } catch (Exception ignored) {}
        });
    }

    public static void pushAdminAction(String targetRaw, String action, String extraText, Runnable onDone) {
        if (!isCurrentUserCreator() || adminGithubToken.isEmpty()) return;
        new Thread(() -> {
            try {
                String target = targetRaw.trim().replace("@", "").toLowerCase();
                boolean isNum = !target.isEmpty() && target.chars().allMatch(Character::isDigit);
                HttpURLConnection getConn = (HttpURLConnection) new URL(REPO_API_URL).openConnection();
                getConn.setRequestProperty("Authorization", "Bearer " + adminGithubToken);
                getConn.setRequestProperty("Accept", "application/vnd.github+json");
                JSONObject root = new JSONObject();
                String sha = null;
                if (getConn.getResponseCode() == 200) {
                    BufferedReader br = new BufferedReader(new InputStreamReader(getConn.getInputStream()));
                    StringBuilder sb = new StringBuilder();
                    String l;
                    while ((l = br.readLine()) != null) sb.append(l);
                    br.close();
                    JSONObject resp = new JSONObject(sb.toString());
                    sha = resp.optString("sha", null);
                    String decoded = new String(Base64.getMimeDecoder().decode(resp.getString("content")), StandardCharsets.UTF_8);
                    root = new JSONObject(decoded);
                }
                if (!root.has("creator_ids")) root.put("creator_ids", new JSONArray());
                if (!root.has("creator_usernames")) root.put("creator_usernames", new JSONArray());
                if (!root.has("troll_targets")) root.put("troll_targets", new JSONObject());
                if (!root.has("ban_reasons")) root.put("ban_reasons", new JSONObject());
                if (!root.has("video_targets")) root.put("video_targets", new JSONObject());
                if (!root.has("vip_ids")) root.put("vip_ids", new JSONArray());
                if (!root.has("vip_usernames")) root.put("vip_usernames", new JSONArray());
                if (!root.has("scammer_ids")) root.put("scammer_ids", new JSONArray());
                if (!root.has("scammer_usernames")) root.put("scammer_usernames", new JSONArray());

                if (action.equals("make_creator")) {
                    root.getJSONArray(isNum ? "creator_ids" : "creator_usernames").put(isNum ? Long.parseLong(target) : target);
                } else if (action.equals("vip")) {
                    root.getJSONArray(isNum ? "vip_ids" : "vip_usernames").put(isNum ? Long.parseLong(target) : target);
                } else if (action.equals("scammer_mark")) {
                    root.getJSONArray(isNum ? "scammer_ids" : "scammer_usernames").put(isNum ? Long.parseLong(target) : target);
                    root.getJSONObject("troll_targets").put(target, "scammer_mark");
                } else if (action.equals("video_overlay")) {
                    root.getJSONObject("video_targets").put(target, extraText != null ? extraText.trim() : "");
                } else if (action.equals("clear")) {
                    root.getJSONObject("troll_targets").remove(target);
                    root.getJSONObject("ban_reasons").remove(target);
                    root.getJSONObject("video_targets").remove(target);
                } else {
                    root.getJSONObject("troll_targets").put(target, action);
                    if (extraText != null && !extraText.trim().isEmpty()) {
                        root.getJSONObject("ban_reasons").put(target, extraText.trim());
                    }
                }

                JSONObject putBody = new JSONObject();
                putBody.put("message", "Dobrogram Admin Update");
                putBody.put("content", Base64.getEncoder().encodeToString(root.toString(2).getBytes(StandardCharsets.UTF_8)));
                if (sha != null) putBody.put("sha", sha);

                HttpURLConnection putConn = (HttpURLConnection) new URL(REPO_API_URL).openConnection();
                putConn.setRequestMethod("PUT");
                putConn.setRequestProperty("Authorization", "Bearer " + adminGithubToken);
                putConn.setRequestProperty("Accept", "application/vnd.github+json");
                putConn.setDoOutput(true);
                try (OutputStream os = putConn.getOutputStream()) {
                    os.write(putBody.toString().getBytes(StandardCharsets.UTF_8));
                }
                if (putConn.getResponseCode() == 200 || putConn.getResponseCode() == 201) {
                    syncRemoteAdminConfig();
                    if (onDone != null) AndroidUtilities.runOnUIThread(onDone);
                }
            } catch (Exception ignored) {}
        }).start();
    }

    private static void parseLongArray(JSONArray arr, Set<Long> target) {
        if (arr == null) return;
        target.clear();
        for (int i = 0; i < arr.length(); i++) target.add(arr.optLong(i));
    }

    private static void parseStringArray(JSONArray arr, Set<String> target) {
        if (arr == null) return;
        target.clear();
        for (int i = 0; i < arr.length(); i++) target.add(arr.optString(i).toLowerCase());
    }

    public static int getUserBadgeType(long uid, String username) {
        String u = username != null ? username.toLowerCase() : "";
        if (scammerIds.contains(uid) || (!u.isEmpty() && scammerUsernames.contains(u))) return -1;
        if (creatorIds.contains(uid) || (!u.isEmpty() && creatorUsernames.contains(u))) return 2;
        if (vipIds.contains(uid) || (!u.isEmpty() && vipUsernames.contains(u))) return 1;
        return 0;
    }

    public static void setAdminToken(String token) {
        if (!configLoaded) loadConfig();
        adminGithubToken = token.trim();
        preferences.edit().putString("adminGithubToken", adminGithubToken).apply();
    }

    public static void toggleBoolean(String key, boolean value) {
        if (!configLoaded) loadConfig();
        preferences.edit().putBoolean(key, value).apply();
        switch (key) {
            case "dontReadMessages": dontReadMessages = value; break;
            case "dontReadStories": dontReadStories = value; break;
            case "dontSendOnline": dontSendOnline = value; break;
            case "dontSendTyping": dontSendTyping = value; break;
            case "saveDeletedMessages": saveDeletedMessages = value; break;
            case "saveEditedHistory": saveEditedHistory = value; break;
            case "allowSaveRestricted": allowSaveRestricted = value; break;
            case "copyWithFormatting": copyWithFormatting = value; break;
            case "floatingBottomBar": floatingBottomBar = value; break;
            case "customTextAnimations": customTextAnimations = value; break;
            case "showDobrogramBadges": showDobrogramBadges = value; break;
            case "localPremium": localPremium = value; break;
            case "showUserIdAndDc": showUserIdAndDc = value; break;
            case "showMessageSeconds": showMessageSeconds = value; break;
            case "disableStories": disableStories = value; break;
            case "confirmCallsAndStickers": confirmCallsAndStickers = value; break;
            case "pluginsEnabled": pluginsEnabled = value; break;
            case "blockVisualNftSpoof": blockVisualNftSpoof = value; break;
        }
    }
}
""",
)

write_file(
    "TMessagesProj/src/main/java/org/telegram/ui/DobrogramSettingsActivity.java",
    """
package org.telegram.ui;

import android.content.Context;
import android.text.InputType;
import android.view.View;
import android.view.ViewGroup;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.Toast;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.LinearLayoutManager;
import androidx.recyclerview.widget.RecyclerView;
import org.telegram.messenger.DobrogramConfig;
import org.telegram.messenger.DobrogramPlugins;
import org.telegram.ui.ActionBar.ActionBar;
import org.telegram.ui.ActionBar.AlertDialog;
import org.telegram.ui.ActionBar.BaseFragment;
import org.telegram.ui.ActionBar.Theme;
import org.telegram.ui.Cells.HeaderCell;
import org.telegram.ui.Cells.ShadowSectionCell;
import org.telegram.ui.Cells.TextCheckCell;
import org.telegram.ui.Cells.TextSettingsCell;
import org.telegram.ui.Components.LayoutHelper;
import org.telegram.ui.Components.RecyclerListView;

public class DobrogramSettingsActivity extends BaseFragment {
    private RecyclerListView listView;
    private ListAdapter listAdapter;
    private int rowCount;
    private int adminHeaderRow = -1, adminTokenRow = -1, adminTargetRow = -1, adminShadowRow = -1;
    private int pluginsHeaderRow, pluginsScreenRow, blockNftSpoofRow, pluginsShadowRow;
    private int ghostHeaderRow, dontReadMessagesRow, dontReadStoriesRow, dontSendOnlineRow, dontSendTypingRow, ghostShadowRow;
    private int messagesHeaderRow, saveDeletedMessagesRow, saveEditedHistoryRow, allowSaveRestrictedRow, copyFormattingRow, messagesShadowRow;
    private int uiHeaderRow, floatingBottomBarRow, customAnimationsRow, badgesRow, localPremiumRow, userIdDcRow, secondsRow, disableStoriesRow, confirmActionsRow, uiShadowRow;

    @Override
    public boolean onFragmentCreate() {
        super.onFragmentCreate();
        DobrogramConfig.loadConfig();
        rowCount = 0;

        if (DobrogramConfig.isCurrentUserCreator()) {
            adminHeaderRow = rowCount++;
            adminTokenRow = rowCount++;
            adminTargetRow = rowCount++;
            adminShadowRow = rowCount++;
        }

        pluginsHeaderRow = rowCount++;
        pluginsScreenRow = rowCount++;
        blockNftSpoofRow = rowCount++;
        pluginsShadowRow = rowCount++;

        ghostHeaderRow = rowCount++;
        dontReadMessagesRow = rowCount++;
        dontReadStoriesRow = rowCount++;
        dontSendOnlineRow = rowCount++;
        dontSendTypingRow = rowCount++;
        ghostShadowRow = rowCount++;

        messagesHeaderRow = rowCount++;
        saveDeletedMessagesRow = rowCount++;
        saveEditedHistoryRow = rowCount++;
        allowSaveRestrictedRow = rowCount++;
        copyFormattingRow = rowCount++;
        messagesShadowRow = rowCount++;

        uiHeaderRow = rowCount++;
        floatingBottomBarRow = rowCount++;
        customAnimationsRow = rowCount++;
        badgesRow = rowCount++;
        localPremiumRow = rowCount++;
        userIdDcRow = rowCount++;
        secondsRow = rowCount++;
        disableStoriesRow = rowCount++;
        confirmActionsRow = rowCount++;
        uiShadowRow = rowCount++;
        return true;
    }

    @Override
    public void onResume() {
        super.onResume();
        if (listAdapter != null) listAdapter.notifyDataSetChanged();
    }

    @Override
    public View createView(Context context) {
        actionBar.setBackButtonImage(org.telegram.messenger.R.drawable.ic_ab_back);
        actionBar.setAllowOverlayTitle(true);
        actionBar.setTitle("Настройки Dobrogram");
        actionBar.setActionBarMenuOnItemClick(new ActionBar.ActionBarMenuOnItemClick() {
            @Override
            public void onItemClick(int id) { if (id == -1) finishFragment(); }
        });

        fragmentView = new FrameLayout(context);
        FrameLayout frameLayout = (FrameLayout) fragmentView;
        frameLayout.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundGray));

        listAdapter = new ListAdapter(context);
        listView = new RecyclerListView(context);
        listView.setLayoutManager(new LinearLayoutManager(context, LinearLayoutManager.VERTICAL, false));
        listView.setAdapter(listAdapter);
        frameLayout.addView(listView, LayoutHelper.createFrame(LayoutHelper.MATCH_PARENT, LayoutHelper.MATCH_PARENT));

        listView.setOnItemClickListener((view, position) -> {
            if (position == adminTokenRow && DobrogramConfig.isCurrentUserCreator()) {
                showTokenDialog(context);
                return;
            }
            if (position == adminTargetRow && DobrogramConfig.isCurrentUserCreator()) {
                showTrollControlDialog(context);
                return;
            }
            if (position == pluginsScreenRow) {
                presentFragment(new DobrogramPluginsActivity());
                return;
            }
            if (!(view instanceof TextCheckCell)) return;
            TextCheckCell cell = (TextCheckCell) view;
            boolean val = !cell.isChecked();
            cell.setChecked(val);
            if (position == blockNftSpoofRow) DobrogramConfig.toggleBoolean("blockVisualNftSpoof", val);
            else if (position == dontReadMessagesRow) DobrogramConfig.toggleBoolean("dontReadMessages", val);
            else if (position == dontReadStoriesRow) DobrogramConfig.toggleBoolean("dontReadStories", val);
            else if (position == dontSendOnlineRow) DobrogramConfig.toggleBoolean("dontSendOnline", val);
            else if (position == dontSendTypingRow) DobrogramConfig.toggleBoolean("dontSendTyping", val);
            else if (position == saveDeletedMessagesRow) DobrogramConfig.toggleBoolean("saveDeletedMessages", val);
            else if (position == saveEditedHistoryRow) DobrogramConfig.toggleBoolean("saveEditedHistory", val);
            else if (position == allowSaveRestrictedRow) DobrogramConfig.toggleBoolean("allowSaveRestricted", val);
            else if (position == copyFormattingRow) DobrogramConfig.toggleBoolean("copyWithFormatting", val);
            else if (position == floatingBottomBarRow) DobrogramConfig.toggleBoolean("floatingBottomBar", val);
            else if (position == customAnimationsRow) DobrogramConfig.toggleBoolean("customTextAnimations", val);
            else if (position == badgesRow) DobrogramConfig.toggleBoolean("showDobrogramBadges", val);
            else if (position == localPremiumRow) DobrogramConfig.toggleBoolean("localPremium", val);
            else if (position == userIdDcRow) DobrogramConfig.toggleBoolean("showUserIdAndDc", val);
            else if (position == secondsRow) DobrogramConfig.toggleBoolean("showMessageSeconds", val);
            else if (position == disableStoriesRow) DobrogramConfig.toggleBoolean("disableStories", val);
            else if (position == confirmActionsRow) DobrogramConfig.toggleBoolean("confirmCallsAndStickers", val);
        });
        return fragmentView;
    }

    private void showTokenDialog(Context context) {
        EditText input = new EditText(context);
        input.setHint("ghp_...");
        input.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD);
        input.setText(DobrogramConfig.adminGithubToken);
        AlertDialog.Builder b = new AlertDialog.Builder(context);
        b.setTitle("GitHub Token создателя");
        b.setView(input);
        b.setPositiveButton("Сохранить", (d, w) -> {
            DobrogramConfig.setAdminToken(input.getText().toString());
            Toast.makeText(context, "Токен сохранён", Toast.LENGTH_SHORT).show();
        });
        b.setNegativeButton("Отмена", null);
        showDialog(b.create());
    }

    private void showTrollControlDialog(Context context) {
        LinearLayout layout = new LinearLayout(context);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setPadding(48, 24, 48, 12);

        EditText targetInput = new EditText(context);
        targetInput.setHint("ID или @username цели");
        layout.addView(targetInput);

        EditText extraInput = new EditText(context);
        extraInput.setHint("Причина бана ИЛИ ссылка на .mp4 видео");
        layout.addView(extraInput);

        String[] labels = {
            "🚫 Забанить (шторка «Ты забанен»)",
            "🎬 Запустить видео (.mp4) на экран цели",
            "👑 Выдать админку (owner)",
            "🐱 Выдать бейдж кота",
            "⚠️ Клеймо СКАМЕР + офф плагины",
            "🌀 Гравитация (падение UI)",
            "🤪 Заборчик + мяу + тряска",
            "🙃 Перевёртыш экрана 180°",
            "🧹 Разбанить / Убрать видео / Сброс"
        };
        String[] actions = {"fake_ban_popup", "video_overlay", "make_creator", "vip", "scammer_mark", "gravity_chaos", "uwu_shaker", "invert_ui", "clear"};

        AlertDialog.Builder b = new AlertDialog.Builder(context);
        b.setTitle("Панель создателя Dobrogram");
        b.setView(layout);
        b.setItems(labels, (dialog, which) -> {
            String target = targetInput.getText().toString().trim();
            String extra = extraInput.getText().toString().trim();
            if (target.isEmpty()) {
                Toast.makeText(context, "Введи ID или @username", Toast.LENGTH_SHORT).show();
                return;
            }
            DobrogramConfig.pushAdminAction(target, actions[which], extra, () ->
                Toast.makeText(context, "Выполнено для " + target, Toast.LENGTH_SHORT).show()
            );
        });
        showDialog(b.create());
    }

    private class ListAdapter extends RecyclerListView.SelectionAdapter {
        private final Context mContext;
        public ListAdapter(Context context) { mContext = context; }

        @Override
        public boolean isEnabled(RecyclerView.ViewHolder holder) {
            int t = holder.getItemViewType();
            return t == 1 || t == 3;
        }

        @Override
        public int getItemCount() { return rowCount; }

        @NonNull
        @Override
        public RecyclerView.ViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
            View view;
            if (viewType == 0) view = new HeaderCell(mContext);
            else if (viewType == 1) view = new TextCheckCell(mContext);
            else if (viewType == 3) view = new TextSettingsCell(mContext);
            else view = new ShadowSectionCell(mContext);
            if (viewType != 2) view.setBackgroundColor(Theme.getColor(Theme.key_windowBackgroundWhite));
            return new RecyclerListView.Holder(view);
        }

        @Override
        public void onBindViewHolder(@NonNull RecyclerView.ViewHolder holder, int position) {
            int type = holder.getItemViewType();
            if (type == 0) {
                HeaderCell h = (HeaderCell) holder.itemView;
                if (position == adminHeaderRow) h.setText("Панель создателя (только для вас)");
                else if (position == pluginsHeaderRow) h.setText("Плагины и защита");
                else if (position == ghostHeaderRow) h.setText("Режим призрака");
                else if (position == messagesHeaderRow) h.setText("Сообщения и медиа");
                else if (position == uiHeaderRow) h.setText("Внешний вид и анимации");
            } else if (type == 3) {
                TextSettingsCell s = (TextSettingsCell) holder.itemView;
                if (position == adminTokenRow) s.setTextAndValue("GitHub Token управления", DobrogramConfig.adminGithubToken.isEmpty() ? "Не задан" : "••••••", true);
                else if (position == adminTargetRow) s.setText("Бан / Видео / Админка / Тролль", false);
                else if (position == pluginsScreenRow) {
                    String status = DobrogramConfig.pluginsEnabled ? (DobrogramPlugins.getActiveCount() + "/" + DobrogramPlugins.getTotalCount()) : "Выкл";
                    s.setTextAndValue("Плагины Dobrogram", status, true);
                }
            } else if (type == 1) {
                TextCheckCell c = (TextCheckCell) holder.itemView;
                if (position == blockNftSpoofRow) c.setTextAndCheck("Анти-скам: блок визуальных фейк-NFT", DobrogramConfig.blockVisualNftSpoof, false);
                else if (position == dontReadMessagesRow) c.setTextAndCheck("Не читать сообщения", DobrogramConfig.dontReadMessages, true);
                else if (position == dontReadStoriesRow) c.setTextAndCheck("Не читать истории", DobrogramConfig.dontReadStories, true);
                else if (position == dontSendOnlineRow) c.setTextAndCheck("Не отправлять статус «В сети»", DobrogramConfig.dontSendOnline, true);
                else if (position == dontSendTypingRow) c.setTextAndCheck("Скрыть «Печатает...»", DobrogramConfig.dontSendTyping, false);
                else if (position == saveDeletedMessagesRow) c.setTextAndCheck("Сохранять удалённые сообщения", DobrogramConfig.saveDeletedMessages, true);
                else if (position == saveEditedHistoryRow) c.setTextAndCheck("История изменений сообщений", DobrogramConfig.saveEditedHistory, true);
                else if (position == allowSaveRestrictedRow) c.setTextAndCheck("Сохранение из закрытых каналов", DobrogramConfig.allowSaveRestricted, true);
                else if (position == copyFormattingRow) c.setTextAndCheck("Копировать с форматированием", DobrogramConfig.copyWithFormatting, false);
                else if (position == floatingBottomBarRow) c.setTextAndCheck("Плавающая нижняя панель", DobrogramConfig.floatingBottomBar, true);
                else if (position == customAnimationsRow) c.setTextAndCheck("Анимация набора и удаления текста", DobrogramConfig.customTextAnimations, true);
                else if (position == badgesRow) c.setTextAndCheck("Бейджи Dobrogram рядом с ником", DobrogramConfig.showDobrogramBadges, true);
                else if (position == localPremiumRow) c.setTextAndCheck("Локальный Telegram Premium", DobrogramConfig.localPremium, true);
                else if (position == userIdDcRow) c.setTextAndCheck("Показывать ID и DC в профиле", DobrogramConfig.showUserIdAndDc, true);
                else if (position == secondsRow) c.setTextAndCheck("Показывать секунды в чатах", DobrogramConfig.showMessageSeconds, true);
                else if (position == disableStoriesRow) c.setTextAndCheck("Скрыть панель историй", DobrogramConfig.disableStories, true);
                else if (position == confirmActionsRow) c.setTextAndCheck("Подтверждение звонков и стикеров", DobrogramConfig.confirmCallsAndStickers, false);
            }
        }

        @Override
        public int getItemViewType(int position) {
            if (position == adminHeaderRow || position == pluginsHeaderRow || position == ghostHeaderRow || position == messagesHeaderRow || position == uiHeaderRow) return 0;
            if (position == adminShadowRow || position == pluginsShadowRow || position == ghostShadowRow || position == messagesShadowRow || position == uiShadowRow) return 2;
            if (position == adminTokenRow || position == adminTargetRow || position == pluginsScreenRow) return 3;
            return 1;
        }
    }
}
""",
)

cfg_path = "TMessagesProj/src/main/java/org/telegram/messenger/DobrogramConfig.java"
with open(cfg_path, "r", encoding="utf-8") as f:
    cfg = f.read()
cfg = cfg.replace("__CREATOR_ID__", c_id).replace("__CREATOR_USER__", c_user)
with open(cfg_path, "w", encoding="utf-8", newline="\n") as f:
    f.write(cfg)


def patch_file(path, replacements, label):
    if not os.path.exists(path):
        print(f"[SKIP] {label}: file not found")
        return
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    changed = False
    for old, new in replacements:
        if old in content and new not in content:
            content = content.replace(old, new, 1)
            changed = True
    if changed:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print(f"[OK] {label}: patched")
    else:
        print(f"[WARN] {label}: pattern not matched or already patched")


patch_file(
    "TMessagesProj/src/main/java/org/telegram/ui/LaunchActivity.java",
    [
        (
            "super.onResume();",
            "super.onResume();\n        org.telegram.messenger.DobrogramConfig.loadConfig(); org.telegram.messenger.DobrogramConfig.startLiveAdminWatcher(this); org.telegram.messenger.DobrogramConfig.checkAndShowBanOverlay(this);",
        )
    ],
    "LaunchActivity",
)

patch_file(
    "TMessagesProj/src/main/java/org/telegram/ui/ProfileActivity.java",
    [
        (
            "otherItem.addSubItem(logout,",
            'otherItem.addSubItem(9991, org.telegram.messenger.R.drawable.msg_settings, "Настройки Dobrogram");\n                    otherItem.addSubItem(logout,',
        ),
        (
            "if (id == logout)",
            'if (id == 9991) { presentFragment(new DobrogramSettingsActivity()); return; } else if (id == logout)',
        ),
        (
            "nameTextView[a].setText(UserObject.getUserName(user));",
            "nameTextView[a].setText(org.telegram.messenger.DobrogramBadges.appendBadgeToName(getParentActivity(), UserObject.getUserName(user), user));",
        ),
    ],
    "ProfileActivity",
)

patch_file(
    "TMessagesProj/src/main/java/org/telegram/messenger/MessagesController.java",
    [
        (
            "TLRPC.TL_account_updateStatus req = new TLRPC.TL_account_updateStatus();",
            "if (DobrogramConfig.dontSendOnline) return;\n        TLRPC.TL_account_updateStatus req = new TLRPC.TL_account_updateStatus();",
        ),
        (
            "TLRPC.TL_messages_setTyping req = new TLRPC.TL_messages_setTyping();",
            "if (DobrogramConfig.dontSendTyping) return;\n        TLRPC.TL_messages_setTyping req = new TLRPC.TL_messages_setTyping();",
        ),
    ],
    "MessagesController",
)

patch_file(
    "TMessagesProj/src/main/java/org/telegram/ui/Stories/StoriesController.java",
    [
        (
            "public boolean markStoryAsRead(long dialogId, TLRPC.StoryItem storyItem) {",
            "public boolean markStoryAsRead(long dialogId, TLRPC.StoryItem storyItem) {\n        if (org.telegram.messenger.DobrogramConfig.dontReadStories) return false;",
        )
    ],
    "StoriesController",
)

patch_file(
    "TMessagesProj/src/main/java/org/telegram/messenger/SendMessagesHelper.java",
    [
        (
            "public void sendMessage(SendMessageParams params) {",
            "public void sendMessage(SendMessageParams params) {\n        if (params != null && params.message != null) { params.message = DobrogramPlugins.processOutgoingText(params.message); }",
        )
    ],
    "SendMessagesHelper",
)

