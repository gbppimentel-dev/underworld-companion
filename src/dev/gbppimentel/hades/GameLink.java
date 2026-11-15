package dev.gbppimentel.hades;
import android.content.Context;import android.os.*;import java.io.*;import java.nio.charset.StandardCharsets;import java.nio.file.Files;import org.json.*;
/** Bundles its own fixed-purpose setup; accepts no user-supplied command or path. */
public final class GameLink {
 static final String[] PAYLOAD={"setup.sh","bridge.sh","release.conf","ThorLive.lua","ThorCatalog.lua","HadesLauncher.exe"};
 static String quote(String s){return "'"+s.replace("'","'\\''")+"'";}
 static void copy(InputStream in,File dest)throws Exception{File next=new File(dest.getPath()+".next");try(InputStream source=in;OutputStream out=new FileOutputStream(next)){byte[] b=new byte[65536];int n;while((n=source.read(b))!=-1)out.write(b,0,n);}if(!next.renameTo(dest))throw new IOException("Could not stage game link");}
 static void stage(Context c)throws Exception{
  File dir=new File(c.getFilesDir(),"link");if(!dir.isDirectory()&&!dir.mkdirs())throw new IOException("Setup folder unavailable");
  for(String p:PAYLOAD)copy(c.getAssets().open("link/"+p),new File(dir,p));
  File apk=new File(c.getApplicationInfo().sourceDir),metadata=new File(dir,"metadata.apk"),tag=new File(dir,"metadata.source");String signature=apk.getPath()+":"+apk.length()+":"+apk.lastModified();
  if(!metadata.isFile()||!tag.isFile()||!signature.equals(new String(Files.readAllBytes(tag.toPath()),StandardCharsets.UTF_8))){copy(new FileInputStream(apk),metadata);metadata.setReadOnly();Files.write(tag.toPath(),signature.getBytes(StandardCharsets.UTF_8));}
 }
 static void command(String command)throws Exception{
  IBinder b=(IBinder)Class.forName("android.os.ServiceManager").getMethod("getService",String.class).invoke(null,"PServerBinder");if(b==null)throw new IOException("This firmware does not expose the supported AYN game-link service.");
  Parcel in=Parcel.obtain(),out=Parcel.obtain();try{in.writeStringArray(new String[]{command,"0"});if(!b.transact(0,in,out,0))throw new IOException("The AYN service did not accept the game-link request.");out.createByteArray();}finally{in.recycle();out.recycle();}
 }
 static JSONObject run(Context c,String action)throws Exception{
  if(!action.equals("probe")&&!action.equals("install")&&!action.equals("remove"))throw new IllegalArgumentException("Invalid setup action");
  if(android.os.Process.myUid()/100000!=0)return state("unsupported","Use the Thor's primary Android user for this release.");
  stage(c);File dir=new File(c.getFilesDir(),"link"),status=new File(dir,"status.txt");if(status.exists()&&!status.delete())throw new IOException("Could not clear setup status");
  command("sh "+quote(new File(dir,"setup.sh").getPath())+" "+action);
  if(!status.isFile())return state("unavailable","The AYN service could not finish the setup check. This firmware may need a different connection method.");
  String[] lines=new String(Files.readAllBytes(status.toPath()),StandardCharsets.UTF_8).split("\n",-1);if(lines.length<4)throw new IOException("Incomplete setup result");
  return state(lines[0],lines[1]).put("gameFound",!lines[2].isEmpty()).put("saveFound",!lines[3].isEmpty()).put("managed",lines.length>4&&lines[4].equals("managed"));
 }
 static JSONObject state(String state,String message){JSONObject j=new JSONObject();try{j.put("state",state).put("message",message);}catch(Exception ignored){}return j;}
 static void snapshot(Context c)throws Exception{command("sh "+quote(new File(c.getFilesDir(),"link/bridge.sh").getPath()));}
}
