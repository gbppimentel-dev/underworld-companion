package dev.gbppimentel.hades;
import android.app.*;import android.os.*;import android.webkit.*;import android.view.*;import android.content.*;import java.io.*;import java.util.*;import java.util.concurrent.*;import org.json.*;
public class MainActivity extends Activity {
 WebView web;Handler handler=new Handler();ExecutorService worker=Executors.newSingleThreadExecutor();boolean active,ready,setupScreen=true,setupBusy;volatile boolean reading,linkReady;JSONObject linkState=GameLink.state("checking","Checking the local Hades installation…");long parsedTime=-1,liveLastAdvance;String current="{}",checkpoint="{}",delivered="",lastLiveKey="",progressCache="";android.content.SharedPreferences prefs;
 String inputRaw="";
 File inputWatch(){return new File(getFilesDir(),"controller.watch");}
 void touchInputWatch(){try{File f=inputWatch();if(!f.exists())f.createNewFile();f.setLastModified(System.currentTimeMillis());}catch(Exception ignored){}}
 Runnable inputPoll=new Runnable(){public void run(){if(!active)return;try{File f=new File(getFilesDir(),"controller.json");if(ready&&!setupScreen&&f.exists()&&f.length()<8192){String raw=new String(java.nio.file.Files.readAllBytes(f.toPath()),"UTF-8");if(!raw.equals(inputRaw)){JSONObject j=new JSONObject(raw);inputRaw=raw;web.evaluateJavascript("controllerInput("+j+")",null);}}}catch(Exception ignored){}handler.postDelayed(this,40);}};
 Runnable poll=new Runnable(){public void run(){if(active){refresh();handler.postDelayed(this,500);}}};
 public void onCreate(Bundle b){super.onCreate(b);getWindow().setFlags(1024,1024);getWindow().getDecorView().setSystemUiVisibility(5894);prefs=getSharedPreferences("dashboard",0);checkpoint=prefs.getString("snapshot","{}");current=waiting(false).toString();progressCache=prefs.getString("progress","");web=new WebView(this);web.setBackgroundColor(0xff101716);setContentView(web);WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(false);s.setAllowFileAccess(false);s.setAllowContentAccess(false);s.setBlockNetworkLoads(true);s.setTextZoom(100);web.addJavascriptInterface(new Bridge(),"Thor");web.setWebViewClient(new WebViewClient(){public void onPageFinished(WebView v,String u){if(u.endsWith("/setup.html")){ready=false;publishSetup();}else{ready=true;deliver();}}public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){return true;}});web.loadUrl("file:///android_asset/setup.html");new File(getFilesDir(),"snapshot.sav").getParentFile().mkdirs();checkLink("probe",true);}
 protected void onResume(){super.onResume();active=true;current=waiting(false).toString();delivered="";deliver();touchInputWatch();handler.removeCallbacks(poll);handler.post(poll);handler.removeCallbacks(inputPoll);handler.post(inputPoll);}
 protected void onPause(){active=false;inputWatch().delete();handler.removeCallbacks(inputPoll);joyY=0;handler.removeCallbacks(joyScroll);handler.removeCallbacks(poll);super.onPause();}
 protected void onDestroy(){active=false;handler.removeCallbacksAndMessages(null);worker.shutdownNow();web.destroy();super.onDestroy();}
 void deliver(){if(ready&&!setupScreen&&linkReady)web.evaluateJavascript("receive("+current+")",null);}
 void message(String error){try{JSONObject j=new JSONObject(current);j.put("error",error);current=j.toString();runOnUiThread(this::deliver);}catch(Exception ignored){}}
 JSONObject waiting(boolean running){try{return new JSONObject().put("connection",new JSONObject().put("state",running?"loading":"waiting")).put("context",new JSONObject().put("profileSelected",false));}catch(Exception e){return new JSONObject();}}
 void refresh(){if(reading||!linkReady||setupScreen)return;reading=true;worker.execute(()->{try{
  touchInputWatch();command();Thread.sleep(100);File f=new File(getFilesDir(),"snapshot.sav");String error=null;
  if(f.exists()&&f.lastModified()!=parsedTime)try{JSONObject j=new JSONObject(SaveReader.summary(SaveReader.read(java.nio.file.Files.readAllBytes(f.toPath()))));if(!progressCache.isEmpty())j.put("progress",new JSONObject(progressCache));j.put("savedAt",f.lastModified());j.put("_mode","checkpoint");j.put("error",JSONObject.NULL);checkpoint=j.toString();parsedTime=f.lastModified();prefs.edit().putString("snapshot",checkpoint).apply();}catch(Exception e){error="Checkpoint is being updated; keeping the last valid state.";}
  JSONObject process=new JSONObject();File processFile=new File(getFilesDir(),"session.json");
  if(processFile.exists()&&processFile.length()<2048)process=new JSONObject(new String(java.nio.file.Files.readAllBytes(processFile.toPath()),"UTF-8"));
  boolean running=process.optBoolean("running",false);String launch=process.optString("launch","");long started=process.optLong("startedAt",Long.MAX_VALUE);
  JSONObject chosen=waiting(running);String key="process:"+launch+":"+running;File live=new File(getFilesDir(),"live.json");
  if(running&&!launch.isEmpty()&&live.exists()&&live.length()>0&&live.length()<=524288&&live.lastModified()+50>=started)try{
   String raw=new String(java.nio.file.Files.readAllBytes(live.toPath()),"UTF-8");int start=raw.lastIndexOf("{\"thorLive\":1,");if(start<0)throw new IOException("No live frame");int end=raw.indexOf('\n',start);raw=raw.substring(start,end<0?raw.length():end).trim();JSONObject frame=new JSONObject(raw);
   if((!frame.has("heroHealth")&&!(frame.optBoolean("contextOnly",false)&&"menu".equals(frame.optJSONObject("context")==null?"":frame.getJSONObject("context").optString("phase"))))||!frame.has("session")||frame.optLong("sequence",0)<1)throw new IOException("Invalid live frame");
   JSONObject context=frame.optJSONObject("context");if(context==null||!context.has("profileSelected"))throw new IOException("Exporter update required");
   boolean selected=context.optBoolean("profileSelected",false)&&!frame.optBoolean("contextOnly",false);
   chosen=selected?new JSONObject(checkpoint):new JSONObject();
   chosen.put("connection",new JSONObject().put("state",selected?"linked":"menu").put("launch",launch));
   String frameKey=frame.getString("session")+":"+frame.getLong("sequence");if(!frameKey.equals(lastLiveKey)){lastLiveKey=frameKey;liveLastAdvance=System.currentTimeMillis();}
   JSONObject header=chosen.optJSONObject("header");if(header==null)header=new JSONObject();JSONObject h=frame.optJSONObject("header");if(h!=null){Iterator<String> names=h.keys();while(names.hasNext()){String n=names.next();header.put(n,h.get(n));}}chosen.put("header",header);
   for(String n:new String[]{"room","depth","time","money","keepsake","traits","resources","heroWeapons","heroHealth","heroMaxHealth","lastStands","paused","progress","offers","context","godMode","equipment","timer","runToken","bosses"})if(frame.has(n))chosen.put(n,frame.get(n));
   if(selected&&frame.has("progress")){String progress=frame.getJSONObject("progress").toString();if(!progress.equals(progressCache)){progressCache=progress;prefs.edit().putString("progress",progress).apply();}}chosen.put("_mode","live");chosen.put("savedAt",live.lastModified());chosen.put("error",JSONObject.NULL);key="live:"+frame.getString("session")+":"+frame.getLong("sequence");error=null;
  }catch(Exception e){error=null;}
  File playFile=new File(getFilesDir(),"playtime.json");if(playFile.exists()&&playFile.length()<2048)try{JSONObject play=new JSONObject(new String(java.nio.file.Files.readAllBytes(playFile.toPath()),"UTF-8"));chosen.put("playtime",play);key+=":play:"+play.optLong("minutes",-1);}catch(Exception ignored){}
  if(error!=null)chosen.put("error",error);else chosen.put("error",JSONObject.NULL);
  if(!key.equals(delivered)||error!=null){delivered=key;current=chosen.toString();runOnUiThread(this::deliver);}
 }catch(Exception e){message("Could not refresh the game connection. "+e.getClass().getSimpleName());}finally{reading=false;}});}
 // Both setup and sampling use a bundled, fixed-purpose private bridge.
 void command()throws Exception{GameLink.snapshot(this);}
 void publishSetup(){if(setupScreen)web.evaluateJavascript("setupState("+linkState.toString()+")",null);}
 void showDashboard(){if(!linkReady)return;setupScreen=false;ready=false;current=waiting(false).toString();delivered="";web.loadUrl("file:///android_asset/index.html");}
 void showSetup(){setupScreen=true;ready=false;inputWatch().delete();joyY=0;handler.removeCallbacks(joyScroll);web.loadUrl("file:///android_asset/setup.html");checkLink("probe",false);}
 void checkLink(String action,boolean autoOpen){if(setupBusy)return;setupBusy=true;worker.execute(()->{JSONObject result;try{result=GameLink.run(this,action);}catch(Exception e){result=GameLink.state("unavailable","The local game-link check could not finish. Check compatibility and try again.");}final JSONObject next=result;runOnUiThread(()->{if(isDestroyed())return;setupBusy=false;linkState=next;linkReady="ready".equals(next.optString("state"));if(autoOpen&&linkReady)showDashboard();else publishSetup();});});}
 public class Bridge {
  @JavascriptInterface public String load(){try{return new JSONObject().put("plans",prefs.getString("plans","[]")).put("giftPlans",prefs.getString("giftPlans","[]")).put("shoppingPlans",prefs.getString("shoppingPlans","[]")).put("spoilers",prefs.getString("spoilers","false")).put("notes",prefs.getString("notes","")).put("quests",prefs.getString("quests","[]")).toString();}catch(Exception e){return "{}";}}
  @JavascriptInterface public void save(String key,String value){if((key.equals("plans")||key.equals("notes")||key.equals("quests")||key.equals("giftPlans")||key.equals("shoppingPlans")||key.equals("spoilers"))&&value.length()<=20000)prefs.edit().putString(key,value).apply();}
  @JavascriptInterface public void openSetup(){runOnUiThread(()->showSetup());}
  @JavascriptInterface public void openCompanion(){runOnUiThread(()->showDashboard());}
  @JavascriptInterface public void closeSetup(){runOnUiThread(()->{if(!setupBusy)finish();});}
  @JavascriptInterface public void setupAction(String action){if(action.equals("probe")||action.equals("install")||action.equals("remove"))runOnUiThread(()->checkLink(action,false));}
  @JavascriptInterface public void refreshNow(){runOnUiThread(()->refresh());}
 }
 float joyY=0;Runnable joyScroll=new Runnable(){public void run(){if(active&&Math.abs(joyY)>.01f){web.evaluateJavascript("scrollController("+(joyY*11)+")",null);handler.postDelayed(this,33);}}};
 public boolean dispatchGenericMotionEvent(MotionEvent e){if((e.getSource()&InputDevice.SOURCE_JOYSTICK)==InputDevice.SOURCE_JOYSTICK&&e.getAction()==MotionEvent.ACTION_MOVE){float y=e.getAxisValue(MotionEvent.AXIS_Y);joyY=Math.abs(y)>.2f?Math.signum(y)*(Math.abs(y)-.2f)/.8f:0;handler.removeCallbacks(joyScroll);if(joyY!=0&&active)handler.post(joyScroll);return true;}return super.dispatchGenericMotionEvent(e);}
 public void onWindowFocusChanged(boolean focus){super.onWindowFocusChanged(focus);if(!focus){joyY=0;handler.removeCallbacks(joyScroll);}}
 public boolean dispatchKeyEvent(KeyEvent e){int k=e.getKeyCode();if(k==KeyEvent.KEYCODE_BUTTON_L1||k==KeyEvent.KEYCODE_BUTTON_R1){if(e.getAction()==0&&e.getRepeatCount()==0)web.evaluateJavascript("cycleTab("+(k==KeyEvent.KEYCODE_BUTTON_R1?1:-1)+")",null);return true;}if(k==KeyEvent.KEYCODE_BUTTON_B){if(e.getAction()==0)web.evaluateJavascript("backToRun()",null);return true;}if(k==KeyEvent.KEYCODE_BUTTON_X){if(e.getAction()==0){if(setupScreen)checkLink("probe",false);else refresh();}return true;}if(k==KeyEvent.KEYCODE_BUTTON_A){if(e.getAction()==0)web.evaluateJavascript("activateSelected()",null);return true;}if(k>=19&&k<=22&&e.getAction()==0){web.evaluateJavascript("moveSelection("+(k==19?-1:k==20?1:k==21?-1:1)+")",null);return true;}return super.dispatchKeyEvent(e);}
}
