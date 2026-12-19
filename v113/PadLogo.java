import java.awt.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;

class PadLogo {
    public static void main(String[] args) throws Exception {
        Path root=Path.of("app/src/main/res");
        int count=0;
        try(var files=Files.walk(root)){
            for(Path p:files.filter(Files::isRegularFile).toList()){
                String name=p.getFileName().toString();
                boolean foreground=name.equals("ic_launcher_foreground.png");
                boolean legacy=name.equals("ic_launcher.png")&&p.getParent().getFileName().toString().startsWith("mipmap");
                if(!foreground&&!legacy)continue;
                BufferedImage source=ImageIO.read(p.toFile());
                if(source==null)throw new IllegalStateException("Cannot decode "+p);
                int w=source.getWidth(),h=source.getHeight();
                // Preserve the same artwork, scale it down only four percent, add edge breathing room.
                int nw=(int)Math.round(w*.96),nh=(int)Math.round(h*.96);
                BufferedImage result=new BufferedImage(w,h,source.getColorModel().hasAlpha()?BufferedImage.TYPE_INT_ARGB:BufferedImage.TYPE_INT_RGB);
                Graphics2D g=result.createGraphics();
                g.setColor(new Color(source.getRGB(0,0),true));g.fillRect(0,0,w,h);
                g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
                g.drawImage(source,(w-nw)/2,(h-nh)/2,nw,nh,null);g.dispose();
                ImageIO.write(result,"png",p.toFile());count++;
            }
        }
        if(count==0)throw new IllegalStateException("No original LUMZA icon resources found");
        System.out.println("Adjusted original launcher artwork with 2% margin on each edge; resources: "+count);
    }
}
